//! Normalized SQLite snapshot experiment for PD-02; distinct from canonical save owner.
use super::R;
use rusqlite::{Connection,TransactionBehavior,params};
use statecraft_reuse_qualification::{demography::Cohort,households::{World,Person}};
use std::collections::BTreeMap;
pub fn init(c:&Connection)->R<()>{
    c.execute_batch("CREATE TABLE IF NOT EXISTS pd_revision(slot INTEGER PRIMARY KEY CHECK(slot=1), revision INTEGER NOT NULL);
    INSERT OR IGNORE INTO pd_revision VALUES(1,0);
    CREATE TABLE IF NOT EXISTS pd_cohorts(id INTEGER PRIMARY KEY CHECK(id BETWEEN 0 AND 7), total INTEGER NOT NULL CHECK(total>=0), named INTEGER NOT NULL CHECK(named>=0 AND named<=total));
    CREATE TABLE IF NOT EXISTS pd_people(id INTEGER PRIMARY KEY, household INTEGER NOT NULL, cohort INTEGER NOT NULL, alive INTEGER NOT NULL CHECK(alive IN(0,1)));")?;Ok(())
}
pub fn save(c:&mut Connection,expected:i64,w:&World)->R<i64>{
    w.validate()?;let tx=c.transaction_with_behavior(TransactionBehavior::Immediate)?;
    let current:i64=tx.query_row("SELECT revision FROM pd_revision WHERE slot=1",[],|r|r.get(0))?;
    if current!=expected{return Err("stale revision".into());}
    let next=current.checked_add(1).ok_or("revision overflow")?;
    tx.execute("DELETE FROM pd_people",[])?;tx.execute("DELETE FROM pd_cohorts",[])?;
    for (i,p) in w.cohorts.iter().enumerate(){tx.execute("INSERT INTO pd_cohorts VALUES(?1,?2,?3)",params![i as i64,i64::try_from(p.total)?,i64::try_from(p.named)?])?;}
    for (&id,p) in &w.people{tx.execute("INSERT INTO pd_people VALUES(?1,?2,?3,?4)",params![i64::try_from(id)?,i64::try_from(p.household)?,p.cohort as i64,p.alive])?;}
    tx.execute("UPDATE pd_revision SET revision=?1 WHERE slot=1",[next])?;tx.commit()?;Ok(next)
}
pub fn load(c:&mut Connection)->R<(i64,World)>{
    let tx=c.transaction()?;
    let rev:i64=tx.query_row("SELECT revision FROM pd_revision WHERE slot=1",[],|r|r.get(0))?;
    let mut cohorts=[Cohort{total:0,named:0};8];let mut seen=0;
    {let mut stmt=tx.prepare("SELECT id,total,named FROM pd_cohorts ORDER BY id")?;
    for row in stmt.query_map([],|r|Ok((r.get::<_,usize>(0)?,Cohort{total:r.get(1)?,named:r.get(2)?})))?{
        let(i,p)=row?;if i!=seen||i>=8{return Err("invalid cohort table".into());}cohorts[i]=p;seen+=1;
    }}
    if seen!=8{return Err("missing cohort snapshot".into());}
    let mut people=BTreeMap::new();
    {let mut stmt=tx.prepare("SELECT id,household,cohort,alive FROM pd_people ORDER BY id")?;
    for row in stmt.query_map([],|r|Ok((r.get::<_,u64>(0)?,Person{household:r.get(1)?,cohort:r.get(2)?,alive:r.get(3)?})))?{let(id,p)=row?;people.insert(id,p);}}
    let w=World{cohorts,people};w.validate()?;tx.commit()?;Ok((rev,w))
}
#[cfg(test)]
mod tests{
    use super::*;
    use statecraft_reuse_qualification::households::Event;
    #[test]fn reopen_and_stale_write(){
        let path=std::env::temp_dir().join(format!("statecraft-pd-{}-{}.sqlite",std::process::id(),std::time::SystemTime::now().duration_since(std::time::UNIX_EPOCH).unwrap().as_nanos()));
        let mut w=World{cohorts:[Cohort{total:100,named:0};8],people:BTreeMap::from([(1,Person{household:1,cohort:0,alive:true})])};w.cohorts[0].named=1;
        {let mut c=Connection::open(&path).unwrap();init(&c).unwrap();assert_eq!(save(&mut c,0,&w).unwrap(),1);}
        {let mut c=Connection::open(&path).unwrap();init(&c).unwrap();assert_eq!(load(&mut c).unwrap(),(1,w.clone()));
        w.apply(Event::MoveHousehold{household:1,territory:2}).unwrap();assert_eq!(save(&mut c,1,&w).unwrap(),2);
        assert!(save(&mut c,1,&w).is_err());assert_eq!(load(&mut c).unwrap(),(2,w));}
        std::fs::remove_file(path).unwrap();
    }
}
