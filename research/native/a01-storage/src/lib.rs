//! A01/R02 research slice; independent DB, not the canonical D04 migration.
use rusqlite::{Connection, Transaction, TransactionBehavior, params, OptionalExtension};
use sha2::{Sha256, Digest};
use statecraft_native_lab::{Value,wire,PROFILE,Phase};
use std::{collections::BTreeMap,path::Path};
type Result<T> = std::result::Result<T, Box<dyn std::error::Error>>;
fn ensure(ok:bool, message:&str)->Result<()> { if ok {Ok(())} else {Err(message.to_owned().into())} }
fn s(x:&str)->Value {Value::Str(x.into())}
fn obj(items:Vec<(&str,Value)>)->Value {Value::Object(items.into_iter().map(|(k,v)|(k.to_owned(),v)).collect::<BTreeMap<_,_>>())}
fn encode(v:&Value)->Result<String>{wire(v).map_err(|e|e.into())}
pub fn digest(text:&str)->String{format!("{:x}",Sha256::digest(text.as_bytes()))}
#[derive(Clone,Debug)]
pub struct Command {pub world:String,pub id:String,pub tick:i64,pub priority:i32,pub delta:i64}
impl Command{
    fn envelope(&self)->Value{
        obj(vec![("world",s(&self.world)),("schedule",s(&self.id)),("command",s(&self.id)),("realm",s("MM")),("kind",s("AdjustCounter")),
            ("version",s("1")),("tick",Value::Int(self.tick)),("phase",s("OWNER_EXECUTION")),("priority",Value::Int(self.priority.into())),
            ("cause",Value::Null),("payload",obj(vec![("delta",Value::Int(self.delta))]))])
    }
    fn validate(&self)->Result<()> {
        ensure(!self.world.is_empty()&&!self.id.is_empty()&&self.tick>=0&&(-1000..=1000).contains(&self.delta),"invalid command")?;
        encode(&self.envelope())?;Ok(())
    }
    pub fn fingerprint(&self)->Result<String>{Ok(digest(&encode(&self.envelope())?))}
    pub fn seal(&self,sequence:i64)->Result<String>{
        ensure(sequence>0,"invalid sequence")?;
        Ok(digest(&encode(&obj(vec![("profile",s(PROFILE)),("sequence",Value::Int(sequence)),("envelope",self.envelope())]))?))
    }
}
const SCHEMA:&str=r#"
CREATE TABLE IF NOT EXISTS world(world TEXT PRIMARY KEY,tick INTEGER NOT NULL CHECK(tick>=0),value INTEGER NOT NULL CHECK(value>=0)) STRICT;
CREATE TABLE IF NOT EXISTS queue(
 world TEXT NOT NULL,id TEXT NOT NULL,tick INTEGER NOT NULL CHECK(tick>=0),priority INTEGER NOT NULL,
 seq INTEGER NOT NULL CHECK(seq>0),delta INTEGER NOT NULL CHECK(delta BETWEEN -1000 AND 1000),
 seal TEXT NOT NULL CHECK(length(seal)=64),status TEXT NOT NULL CHECK(status IN ('PENDING','COMPLETED','REJECTED')),
 PRIMARY KEY(world,id),UNIQUE(world,seq),FOREIGN KEY(world) REFERENCES world(world)) STRICT;
CREATE INDEX IF NOT EXISTS queue_due ON queue(world,status,tick,priority,seq,id);
CREATE TABLE IF NOT EXISTS receipt(world TEXT NOT NULL,id TEXT NOT NULL,fp TEXT NOT NULL,status TEXT NOT NULL CHECK(status IN ('APPLIED','REJECTED')),
 tick INTEGER NOT NULL,PRIMARY KEY(world,id),FOREIGN KEY(world,id) REFERENCES queue(world,id)) STRICT;
CREATE TABLE IF NOT EXISTS fact(world TEXT NOT NULL,id TEXT NOT NULL,before_value INTEGER NOT NULL,after_value INTEGER NOT NULL,
 PRIMARY KEY(world,id),FOREIGN KEY(world,id) REFERENCES receipt(world,id)) STRICT;
"#;
pub fn open(path:&Path)->Result<Connection>{
    let db=Connection::open(path)?;
    db.busy_timeout(std::time::Duration::from_secs(5))?;
    db.pragma_update(None,"foreign_keys","ON")?;
    let mode:String=db.query_row("PRAGMA journal_mode=WAL",[],|r|r.get(0))?;
    ensure(mode=="wal","WAL unavailable")?;
    db.pragma_update(None,"synchronous","FULL")?;
    let version:i64=db.query_row("PRAGMA user_version",[],|r|r.get(0))?;
    ensure(version==0||version==1,"unsupported save version")?;
    if version==0 {db.execute_batch(&format!("BEGIN IMMEDIATE;{SCHEMA} PRAGMA user_version=1; COMMIT;"))?;}
    Ok(db)
}
pub fn init(db:&mut Connection,world:&str)->Result<()>{
    ensure(!world.is_empty(),"world required")?;
    db.execute("INSERT INTO world VALUES(?,0,0)",[world])?;Ok(())
}
fn clock(tx:&Transaction<'_>,world:&str)->Result<i64>{Ok(tx.query_row("SELECT tick FROM world WHERE world=?",[world],|r|r.get(0))?)}
#[derive(Debug)]
struct Row{cmd:Command,seq:i64,seal:String,status:String}
fn rows(tx:&Transaction<'_>,world:&str)->Result<Vec<Row>>{
    let mut stmt=tx.prepare("SELECT id,tick,priority,seq,delta,seal,status FROM queue WHERE world=? ORDER BY tick,priority,seq,id")?;
    let rows=stmt.query_map([world],|r|Ok(Row{cmd:Command{world:world.into(),id:r.get(0)?,tick:r.get(1)?,priority:r.get(2)?,delta:r.get(4)?},seq:r.get(3)?,seal:r.get(5)?,status:r.get(6)?}))?.collect::<rusqlite::Result<Vec<_>>>()?;
    for r in &rows{
        r.cmd.validate()?;
        ensure(r.seal==r.cmd.seal(r.seq)?,"seal mismatch")?;
        let receipt:Option<(String,String,i64)>=tx.query_row("SELECT fp,status,tick FROM receipt WHERE world=? AND id=?",params![world,r.cmd.id],|x|Ok((x.get(0)?,x.get(1)?,x.get(2)?))).optional()?;
        let fact:Option<(i64,i64)>=tx.query_row("SELECT before_value,after_value FROM fact WHERE world=? AND id=?",params![world,r.cmd.id],|x|Ok((x.get(0)?,x.get(1)?))).optional()?;
        match r.status.as_str(){
            "PENDING"=>ensure(receipt.is_none()&&fact.is_none(),"pending has effects")?,
            "COMPLETED"=>{
                ensure(receipt==Some((r.cmd.fingerprint()?,"APPLIED".into(),r.cmd.tick)),"receipt mismatch")?;
                ensure(fact.is_some_and(|(a,b)|a>=0&&b>=0&&a.checked_add(r.cmd.delta)==Some(b)),"fact mismatch")?;
            },
            "REJECTED"=>ensure(receipt==Some((r.cmd.fingerprint()?,"REJECTED".into(),r.cmd.tick))&&fact.is_none(),"rejection mismatch")?,
            _=>return Err("unknown status".into())
        }
    }
    Ok(rows)
}
pub fn enqueue(db:&mut Connection,c:&Command)->Result<()>{
    c.validate()?;
    let tx=db.transaction_with_behavior(TransactionBehavior::Immediate)?;
    rows(&tx,&c.world)?;
    ensure(c.tick>clock(&tx,&c.world)?,"not strictly future")?;
    let seq:i64=tx.query_row("SELECT coalesce(max(seq),0)+1 FROM queue WHERE world=?",[&c.world],|r|r.get(0))?;
    tx.execute("INSERT INTO queue VALUES(?,?,?,?,?,?,?,'PENDING')",params![c.world,c.id,c.tick,c.priority,seq,c.delta,c.seal(seq)?])?;
    tx.commit()?;Ok(())
}
pub fn advance(db:&mut Connection,world:&str,tick:i64)->Result<()>{
    let tx=db.transaction_with_behavior(TransactionBehavior::Immediate)?;
    let q=rows(&tx,world)?;
    ensure(tick>=clock(&tx,world)?,"clock regression")?;
    ensure(q.iter().find(|r|r.status=="PENDING").map_or(true,|r|tick<=r.cmd.tick),"skip pending")?;
    tx.execute("UPDATE world SET tick=? WHERE world=?",params![tick,world])?;tx.commit()?;Ok(())
}
pub fn dispatch(db:&mut Connection,world:&str,id:&str,fault:bool)->Result<&'static str>{
    let tx=db.transaction_with_behavior(TransactionBehavior::Immediate)?;
    let q=rows(&tx,world)?;
    let row=q.iter().find(|r|r.cmd.id==id).ok_or("unknown command")?;
    if row.status!="PENDING" {return Ok(if row.status=="COMPLETED"{"REPLAY"}else{"REPLAY_REJECTED"});}
    ensure(clock(&tx,world)?==row.cmd.tick,"not due")?;
    ensure(q.iter().find(|r|r.status=="PENDING").is_some_and(|r|r.cmd.id==id),"wrong order")?;
    let before:i64=tx.query_row("SELECT value FROM world WHERE world=?",[world],|r|r.get(0))?;
    let after=before.checked_add(row.cmd.delta).ok_or("counter overflow")?;
    let applied=after>=0;
    tx.execute("INSERT INTO receipt VALUES(?,?,?,?,?)",params![world,id,row.cmd.fingerprint()?,if applied{"APPLIED"}else{"REJECTED"},row.cmd.tick])?;
    if applied{
        tx.execute("UPDATE world SET value=? WHERE world=?",params![after,world])?;
        tx.execute("INSERT INTO fact VALUES(?,?,?,?)",params![world,id,before,after])?;
    }
    if fault{return Err("injected before commit".into());}
    tx.execute("UPDATE queue SET status=? WHERE world=? AND id=?",params![if applied{"COMPLETED"}else{"REJECTED"},world,id])?;
    tx.commit()?;
    Ok(if applied{"APPLIED"}else{"REJECTED"})
}
pub fn snapshot(db:&mut Connection,world:&str)->Result<String>{
    let tx=db.transaction_with_behavior(TransactionBehavior::Immediate)?;
    let q=rows(&tx,world)?;
    let value:i64=tx.query_row("SELECT value FROM world WHERE world=?",[world],|r|r.get(0))?;
    // Reconcile complete applied history against owner state; exact sequence of committed facts is queue order.
    let mut reconciled=0i64;
    let mut records=vec![];
    for r in q{
        if r.status=="COMPLETED"{
            let (before,after):(i64,i64)=tx.query_row("SELECT before_value,after_value FROM fact WHERE world=? AND id=?",params![world,r.cmd.id],|x|Ok((x.get(0)?,x.get(1)?)))?;
            ensure(before==reconciled,"history discontinuity")?;reconciled=after;
        }
        records.push(obj(vec![("id",s(&r.cmd.id)),("seq",Value::Int(r.seq)),("status",s(&r.status)),("fp",s(&r.cmd.fingerprint()?)),("seal",s(&r.seal))]));
    }
    ensure(value==reconciled,"owner state mismatch")?;
    let body=encode(&obj(vec![("world",s(world)),("tick",Value::Int(clock(&tx,world)?)),("value",Value::Int(value)),("queue",Value::Array(records))]))?;
    tx.commit()?;Ok(body)
}
pub fn sqlite_version()->&'static str{rusqlite::version()}
