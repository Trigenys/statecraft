//! Public construction candidate: budget, milestone funding, acceptance, activation.
use crate::{R,finance::{self,Book,Line}};
use rusqlite::{Connection,TransactionBehavior,OptionalExtension,params};
#[derive(Clone,Copy,Debug,PartialEq,Eq)]
pub struct Project{pub id:i64,pub treasury:i64,pub builder:i64,pub budget:i64,pub origin:i64,pub destination:i64,pub days:i64,pub tariff:i64,pub capacity:i64,pub duration:i64}
pub fn init(c:&Connection)->R<()>{
 crate::supply::init(c)?;
 c.execute_batch("CREATE TABLE IF NOT EXISTS ip_project(id INTEGER PRIMARY KEY,treasury INTEGER NOT NULL,builder INTEGER NOT NULL,budget INTEGER NOT NULL,spent INTEGER NOT NULL DEFAULT 0,progress INTEGER NOT NULL DEFAULT 0,accepted INTEGER NOT NULL DEFAULT 0,origin INTEGER NOT NULL,destination INTEGER NOT NULL,days INTEGER NOT NULL,tariff INTEGER NOT NULL,capacity INTEGER NOT NULL);
 CREATE TABLE IF NOT EXISTS ip_schedule(project INTEGER PRIMARY KEY REFERENCES ip_project(id),start INTEGER NOT NULL,duration INTEGER NOT NULL CHECK(duration>0));
 CREATE TABLE IF NOT EXISTS ip_schedule_migration(project INTEGER PRIMARY KEY REFERENCES ip_project(id),source TEXT NOT NULL);
 CREATE TABLE IF NOT EXISTS ip_maintenance(id TEXT PRIMARY KEY,link INTEGER NOT NULL REFERENCES sc_links(id),treasury INTEGER NOT NULL,builder INTEGER NOT NULL,cost INTEGER NOT NULL,restore INTEGER NOT NULL);
 CREATE TABLE IF NOT EXISTS ip_milestone(project INTEGER NOT NULL REFERENCES ip_project(id),progress INTEGER NOT NULL,cost INTEGER NOT NULL,PRIMARY KEY(project,progress));")?;Ok(())
}
pub fn approve(c:&mut Connection,p:Project)->R<()>{
 if p.id<=0||p.budget<=0||p.treasury==p.builder||p.origin==p.destination||!(0..=3).contains(&p.origin)||!(0..=3).contains(&p.destination)||!(1..=365).contains(&p.days)||p.tariff<0||p.capacity<=0||!(1..=36500).contains(&p.duration){return Err("invalid project".into());}
 let tx=c.transaction_with_behavior(TransactionBehavior::Immediate)?;
 for(id,kind)in [(p.treasury,"treasury"),(p.builder,"firm")]{
  let actual:String=tx.query_row("SELECT kind FROM sc_entities WHERE id=?1",[id],|r|r.get(0))?;if actual!=kind{return Err("invalid project actor".into());}
 }
 tx.execute("INSERT INTO ip_project(id,treasury,builder,budget,origin,destination,days,tariff,capacity) VALUES(?1,?2,?3,?4,?5,?6,?7,?8,?9)",params![p.id,p.treasury,p.builder,p.budget,p.origin,p.destination,p.days,p.tariff,p.capacity])?;
 let start:i64=tx.query_row("SELECT COALESCE(MAX(tick),0) FROM sc_cycles",[],|r|r.get(0))?;
 tx.execute("INSERT INTO ip_schedule VALUES(?1,?2,?3)",params![p.id,start,p.duration])?;tx.commit()?;Ok(())
}
fn cash(c:&Connection,e:i64)->R<i64>{Ok(c.query_row("SELECT COALESCE(SUM(CASE WHEN debit=1 THEN amount ELSE -amount END),0) FROM finance_lines WHERE entity=?1 AND currency='USD' AND account=1000",[e],|r|r.get(0))?)}
fn book(e:i64,a:u16,b:u16,v:i64)->Book{Book{entity:e as u64,currency:"USD".into(),lines:vec![Line{account:a,debit:true,amount:v},Line{account:b,debit:false,amount:v}]}}
pub fn milestone(c:&mut Connection,id:i64,progress:i64,cost:i64)->R<bool>{
 if !(1..=10000).contains(&progress)||cost<=0{return Err("invalid milestone".into());}
 let tx=c.transaction_with_behavior(TransactionBehavior::Immediate)?;
 if let Some(old)=tx.query_row("SELECT cost FROM ip_milestone WHERE project=?1 AND progress=?2",params![id,progress],|r|r.get::<_,i64>(0)).optional()?{
  if old!=cost{return Err("milestone conflict".into());}tx.commit()?;return Ok(false)
 }
 let(t,b,budget,spent,old,accepted):(i64,i64,i64,i64,i64,bool)=tx.query_row("SELECT treasury,builder,budget,spent,progress,accepted FROM ip_project WHERE id=?1",[id],|r|Ok((r.get(0)?,r.get(1)?,r.get(2)?,r.get(3)?,r.get(4)?,r.get(5)?)))?;
 let (start,duration):(i64,i64)=tx.query_row("SELECT start,duration FROM ip_schedule WHERE project=?1",[id],|r|Ok((r.get(0)?,r.get(1)?)))?;
 let now:i64=tx.query_row("SELECT COALESCE(MAX(tick),0) FROM sc_cycles",[],|r|r.get(0))?;
 if i128::from(progress)*i128::from(duration)>i128::from(now-start)*10000{return Err("milestone ahead of schedule".into());}
 let next=spent.checked_add(cost).ok_or("overflow")?;
 if accepted||progress<=old||next>budget||cash(&tx,t)?<cost{return Err("milestone not funded or invalid".into());}
 if !finance::post_in(&tx,&format!("ip:{id}:{progress}"),&[book(t,1600,1000,cost),book(b,1000,4500,cost)])?{return Err("unexpected journal replay".into());}
 tx.execute("INSERT INTO ip_milestone VALUES(?1,?2,?3)",params![id,progress,cost])?;
 tx.execute("UPDATE ip_project SET spent=?1,progress=?2 WHERE id=?3",params![next,progress,id])?;
 tx.commit()?;Ok(true)
}
// Legacy project schedules are supplied from explicit evidence, never inferred.
pub fn migrate_schedule(c:&mut Connection,id:i64,start:i64,duration:i64,source:&str)->R<bool>{
 if start<0||!(1..=36500).contains(&duration)||source.trim().is_empty()||source.len()>512{return Err("invalid schedule evidence".into());}
 let tx=c.transaction_with_behavior(TransactionBehavior::Immediate)?;
 if let Some((old_start,old_duration,old_source))=tx.query_row("SELECT s.start,s.duration,m.source FROM ip_schedule s JOIN ip_schedule_migration m ON m.project=s.project WHERE s.project=?1",[id],|r|Ok((r.get::<_,i64>(0)?,r.get::<_,i64>(1)?,r.get::<_,String>(2)?))).optional()?{
  if (old_start,old_duration,old_source.as_str())!=(start,duration,source){return Err("migration conflict".into());}
  tx.commit()?;return Ok(false);
 }
 let progress:i64=tx.query_row("SELECT progress FROM ip_project WHERE id=?1",[id],|r|r.get(0))?;
 let now:i64=tx.query_row("SELECT COALESCE(MAX(tick),0) FROM sc_cycles",[],|r|r.get(0))?;
 if start>now||i128::from(progress)*i128::from(duration)>i128::from(now-start)*10000{return Err("schedule contradicts recorded progress".into());}
 tx.execute("INSERT INTO ip_schedule VALUES(?1,?2,?3)",params![id,start,duration])?;
 tx.execute("INSERT INTO ip_schedule_migration VALUES(?1,?2)",params![id,source])?;tx.commit()?;Ok(true)
}
pub fn maintenance(c:&mut Connection,id:&str,link:i64,treasury:i64,builder:i64,cost:i64,restore:i64)->R<bool>{
 if id.is_empty()||id.len()>100||cost<=0||!(1..=10000).contains(&restore)||treasury==builder{return Err("invalid maintenance".into());}
 let tx=c.transaction_with_behavior(TransactionBehavior::Immediate)?;
 if let Some(old)=tx.query_row("SELECT link,treasury,builder,cost,restore FROM ip_maintenance WHERE id=?1",[id],|r|Ok((r.get::<_,i64>(0)?,r.get::<_,i64>(1)?,r.get::<_,i64>(2)?,r.get::<_,i64>(3)?,r.get::<_,i64>(4)?))).optional()?{
  if old!=(link,treasury,builder,cost,restore){return Err("maintenance conflict".into());}tx.commit()?;return Ok(false);
 }
 for(e,k)in [(treasury,"treasury"),(builder,"firm")]{let actual:String=tx.query_row("SELECT kind FROM sc_entities WHERE id=?1",[e],|r|r.get(0))?;if actual!=k{return Err("invalid maintenance actor".into());}}
 let health:i64=tx.query_row("SELECT health FROM sc_condition WHERE link=?1",[link],|r|r.get(0))?;
 if health>=10000||cash(&tx,treasury)?<cost{return Err("maintenance unnecessary or unfunded".into());}
 if !finance::post_in(&tx,&format!("maint:{id}"),&[book(treasury,5400,1000,cost),book(builder,1000,4500,cost)])?{return Err("unexpected journal replay".into());}
 tx.execute("UPDATE sc_condition SET health=MIN(10000,health+?1) WHERE link=?2",params![restore,link])?;
 tx.execute("INSERT INTO ip_maintenance VALUES(?1,?2,?3,?4,?5,?6)",params![id,link,treasury,builder,cost,restore])?;tx.commit()?;Ok(true)
}
pub fn accept(c:&mut Connection,id:i64)->R<bool>{
 let tx=c.transaction_with_behavior(TransactionBehavior::Immediate)?;
 let(progress,accepted):(i64,bool)=tx.query_row("SELECT progress,accepted FROM ip_project WHERE id=?1",[id],|r|Ok((r.get(0)?,r.get(1)?)))?;
 if accepted{tx.commit()?;return Ok(false)}
 if progress!=10000{return Err("not completed".into());}
 tx.execute("INSERT INTO sc_links(id,origin,destination,mode,days,tariff,capacity,open) SELECT id,origin,destination,'road',days,tariff,capacity,1 FROM ip_project WHERE id=?1",[id])?;
 tx.execute("UPDATE ip_project SET accepted=1 WHERE id=?1",[id])?;tx.commit()?;Ok(true)
}
#[cfg(test)]mod tests{
 use super::*;
 #[test]fn legacy_project_schedule_migration(){
  let mut c=Connection::open_in_memory().unwrap();init(&c).unwrap();
  c.execute_batch("INSERT INTO sc_entities VALUES(1,'treasury',0),(2,'firm',0); INSERT INTO sc_cycles VALUES(5,'legacy'); INSERT INTO ip_project(id,treasury,builder,budget,spent,progress,origin,destination,days,tariff,capacity) VALUES(7,1,2,800,400,5000,0,1,2,3,10);").unwrap();
  assert!(migrate_schedule(&mut c,7,4,10,"fixture record").is_err());
  assert!(migrate_schedule(&mut c,7,0,10,"fixture record").unwrap());
  assert!(!migrate_schedule(&mut c,7,0,10,"fixture record").unwrap());
  assert!(migrate_schedule(&mut c,7,0,9,"fixture record").is_err());
  assert_eq!(c.query_row("SELECT spent FROM ip_project WHERE id=7",[],|r|r.get::<_,i64>(0)).unwrap(),400);
  assert_eq!(c.query_row("SELECT progress FROM ip_project WHERE id=7",[],|r|r.get::<_,i64>(0)).unwrap(),5000);
 }
 #[test]fn funded_acceptance_and_replay(){
  let mut c=Connection::open_in_memory().unwrap();init(&c).unwrap();
  c.execute_batch("INSERT INTO sc_entities VALUES(1,'treasury',0),(2,'firm',0);").unwrap();
  finance::post(&mut c,"fund",&[book(1,1000,3000,1000)]).unwrap();
  approve(&mut c,Project{id:7,treasury:1,builder:2,budget:800,origin:0,destination:1,days:2,tariff:3,capacity:10,duration:2}).unwrap();
  assert!(accept(&mut c,7).is_err());assert!(milestone(&mut c,7,5000,400).is_err());
  c.execute("INSERT INTO sc_cycles VALUES(1,\'fixture\')",[]).unwrap();assert!(milestone(&mut c,7,5000,400).unwrap());
  assert!(!milestone(&mut c,7,5000,400).unwrap());assert!(milestone(&mut c,7,10000,500).is_err());
  assert_eq!(cash(&c,1).unwrap(),600);assert!(milestone(&mut c,7,10000,400).is_err());
  c.execute("INSERT INTO sc_cycles VALUES(2,\'fixture\')",[]).unwrap();assert!(milestone(&mut c,7,10000,400).unwrap());
  assert!(accept(&mut c,7).unwrap());assert!(!accept(&mut c,7).unwrap());
  assert_eq!(cash(&c,1).unwrap(),200);assert_eq!(cash(&c,2).unwrap(),800);
  assert_eq!(c.query_row("SELECT capacity FROM sc_links WHERE id=7 AND open=1",[],|r|r.get::<_,i64>(0)).unwrap(),10);
  c.execute("INSERT INTO sc_condition VALUES(7,5000,100)",[]).unwrap();assert!(maintenance(&mut c,"repair",7,1,2,50,3000).unwrap());assert!(!maintenance(&mut c,"repair",7,1,2,50,3000).unwrap());assert_eq!(cash(&c,1).unwrap(),150);
  assert_eq!(c.query_row("SELECT health FROM sc_condition WHERE link=7",[],|r|r.get::<_,i64>(0)).unwrap(),8000);
 }
}
