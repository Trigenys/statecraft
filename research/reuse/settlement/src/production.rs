//! OpenVic-inspired input bottleneck and workforce throughput, MIT notice ../../licenses/openvic-MIT.txt.
//! Research-only integrated production/sale using the existing market and Beankeeper journal.
//! Integer quantities, single firm, household, currency; no production owner integration.
use rusqlite::{Connection,TransactionBehavior,OptionalExtension,params};
use statecraft_reuse_qualification::market::{self,Buy,Sell,PriceRule};
use crate::{R,finance::{self,Book,Line}};
#[derive(Clone,Copy,Debug,PartialEq,Eq)]
pub struct Recipe{pub input_per_batch:i64,pub output_per_batch:i64,pub batches_per_worker:i64,pub wage_per_batch:i64}
#[derive(Clone,Copy,Debug,PartialEq,Eq)]
pub struct Plan{pub firm:i64,pub household:i64,pub employed:i64,pub max_batches:i64,pub demand:i64,pub price:i64,pub recipe:Recipe}
#[derive(Clone,Copy,Debug,PartialEq,Eq)]
pub struct Outcome{pub batches:i64,pub output:i64,pub sold:i64,pub price:i64,pub wages:i64,pub material_cost:i64,pub cost_sold:i64,pub revenue:i64,pub replay:bool}
pub fn init(c:&Connection)->R<()>{
 finance::init(c)?;
 c.execute_batch("CREATE TABLE IF NOT EXISTS production_stock(entity INTEGER NOT NULL,good INTEGER NOT NULL,quantity INTEGER NOT NULL CHECK(quantity>=0),value INTEGER NOT NULL CHECK(value>=0),PRIMARY KEY(entity,good));
 CREATE TABLE IF NOT EXISTS production_labor(household INTEGER PRIMARY KEY,adult_workers INTEGER NOT NULL CHECK(adult_workers>=0));
 CREATE TABLE IF NOT EXISTS production_receipt(id TEXT PRIMARY KEY,request TEXT NOT NULL,batches INTEGER NOT NULL,output INTEGER NOT NULL,sold INTEGER NOT NULL,price INTEGER NOT NULL,wages INTEGER NOT NULL,material_cost INTEGER NOT NULL,cost_sold INTEGER NOT NULL,revenue INTEGER NOT NULL);")?;Ok(())
}
fn mul(a:i64,b:i64)->R<i64>{Ok(a.checked_mul(b).ok_or("overflow")?)}
fn add(a:i64,b:i64)->R<i64>{Ok(a.checked_add(b).ok_or("overflow")?)}
fn stock(c:&Connection,e:i64,g:i64)->R<(i64,i64)>{Ok(c.query_row("SELECT quantity,value FROM production_stock WHERE entity=?1 AND good=?2",params![e,g],|r|Ok((r.get(0)?,r.get(1)?)))?)}
fn cash(c:&Connection,e:i64)->R<i64>{Ok(c.query_row("SELECT COALESCE(SUM(CASE WHEN debit=1 THEN amount ELSE -amount END),0) FROM finance_lines WHERE entity=?1 AND currency='USD' AND account=1000",[e],|r|r.get(0))?)}
fn inventory(c:&Connection,e:i64)->R<i64>{Ok(c.query_row("SELECT COALESCE(SUM(CASE WHEN debit=1 THEN amount ELSE -amount END),0) FROM finance_lines WHERE entity=?1 AND currency='USD' AND account=1200",[e],|r|r.get(0))?)}
fn reconcile(c:&Connection,e:i64)->R<()>{
 let raw=stock(c,e,1)?;let finished=stock(c,e,2)?;
 if (raw.0==0&&raw.1!=0)||(finished.0==0&&finished.1!=0)||inventory(c,e)?!=add(raw.1,finished.1)?||cash(c,e)?<0{return Err("inventory or cash mismatch".into());}Ok(())
}
fn share(value:i64,qty:i64,take:i64)->R<i64>{
 if qty<0||value<0||take<0||take>qty{return Err("invalid inventory".into());}
 if take==0{return Ok(0);}
 Ok(i64::try_from(i128::from(value)*i128::from(take)/i128::from(qty))?)
}
fn line(account:u16,debit:bool,amount:i64)->Line{Line{account,debit,amount}}
fn book(e:i64,lines:Vec<Line>)->Book{Book{entity:e as u64,currency:"USD".into(),lines:lines.into_iter().filter(|x|x.amount>0).collect()}}
pub fn run(c:&mut Connection,id:&str,p:Plan)->R<Outcome>{
 let r=p.recipe;
 if id.is_empty()||id.len()>100||p.firm<=0||p.household<=0||p.firm==p.household||p.employed<0||p.max_batches<0||p.demand<0||p.price<50||p.price>150||r.input_per_batch<=0||r.output_per_batch<=0||r.batches_per_worker<=0||r.wage_per_batch<=0{return Err("invalid production plan".into());}
 let request=format!("v1:{p:?}");let tx=c.transaction_with_behavior(TransactionBehavior::Immediate)?;
 if let Some((old,out))=tx.query_row("SELECT request,batches,output,sold,price,wages,material_cost,cost_sold,revenue FROM production_receipt WHERE id=?1",[id],|row|Ok((row.get::<_,String>(0)?,Outcome{batches:row.get(1)?,output:row.get(2)?,sold:row.get(3)?,price:row.get(4)?,wages:row.get(5)?,material_cost:row.get(6)?,cost_sold:row.get(7)?,revenue:row.get(8)?,replay:true}))).optional()?{
  if old!=request{return Err("production id conflict".into());}tx.commit()?;return Ok(out)
 }
 reconcile(&tx,p.firm)?;
 let available:i64=tx.query_row("SELECT adult_workers FROM production_labor WHERE household=?1",[p.household],|r|r.get(0))?;
 if p.employed>available{return Err("workforce unavailable".into());}
 let company_cash=cash(&tx,p.firm)?;let household_cash=cash(&tx,p.household)?;
 if household_cash<0{return Err("negative household cash".into());}
 let (raw_qty,raw_value)=stock(&tx,p.firm,1)?;let(old_qty,old_value)=stock(&tx,p.firm,2)?;
 // Selective adaptation of ArtisanalProducer::calculate_inputs: bottleneck
 // over stock/workforce, plus cash affordability and whole-batch constraint.
 let batches=p.max_batches.min(mul(p.employed,r.batches_per_worker)?).min(raw_qty/r.input_per_batch).min(company_cash/r.wage_per_batch);
 let input=mul(batches,r.input_per_batch)?;let output=mul(batches,r.output_per_batch)?;let wages=mul(batches,r.wage_per_batch)?;
 let material_cost=share(raw_value,raw_qty,input)?;
 let new_qty=add(old_qty,output)?;let new_value=add(old_value,add(material_cost,wages)?)?;
 if wages>0{
  // Raw -> finished stock is within one inventory account. Wages capitalize
  // production cost; household receives wages. No duplicate cash store.
  let books=[book(p.firm,vec![line(1200,true,wages),line(1000,false,wages)]),book(p.household,vec![line(1000,true,wages),line(4300,false,wages)])];
  if !finance::post_in(&tx,&format!("prod:{id}:wage"),&books)?{return Err("unexpected journal replay".into());}
 }
 let c=market::clear(p.price as u64,PriceRule{floor:50,ceiling:150,step:10},&[Buy{id:p.household as u64,demand:p.demand as u64,budget:cash(&tx,p.household)? as u64}],&[Sell{id:p.firm as u64,supply:new_qty as u64}])?;
 let sold=i64::try_from(c.quantity)?;let price=i64::try_from(c.price)?;let revenue=mul(sold,price)?;let cost_sold=share(new_value,new_qty,sold)?;
 if sold>0{
  let sale=finance::sale(p.firm as u64,"USD",revenue,cost_sold,0)?;
  let buyer=book(p.household,vec![line(5300,true,revenue),line(1000,false,revenue)]);
  if !finance::post_in(&tx,&format!("prod:{id}:sale"),&[sale,buyer])?{return Err("unexpected journal replay".into());}
 }
 tx.execute("UPDATE production_stock SET quantity=?1,value=?2 WHERE entity=?3 AND good=1",params![raw_qty-input,raw_value-material_cost,p.firm])?;
 tx.execute("UPDATE production_stock SET quantity=?1,value=?2 WHERE entity=?3 AND good=2",params![new_qty-sold,new_value-cost_sold,p.firm])?;
 reconcile(&tx,p.firm)?;
 if cash(&tx,p.household)?<0||add(cash(&tx,p.firm)?,cash(&tx,p.household)?)?!=add(company_cash,household_cash)?{return Err("cash conservation".into());}
 tx.execute("INSERT INTO production_receipt VALUES(?1,?2,?3,?4,?5,?6,?7,?8,?9,?10)",params![id,request,batches,output,sold,price,wages,material_cost,cost_sold,revenue])?;
 tx.commit()?;Ok(Outcome{batches,output,sold,price,wages,material_cost,cost_sold,revenue,replay:false})
}
#[cfg(test)]
mod tests{
 use super::*;
 fn setup(raw:i64)->Connection{
  let mut c=Connection::open_in_memory().unwrap();init(&c).unwrap();
  c.execute("INSERT INTO production_stock VALUES(1,1,?1,?2),(1,2,0,0)",params![raw,raw*10]).unwrap();
  c.execute("INSERT INTO production_labor VALUES(2,5)",[]).unwrap();
  finance::post(&mut c,"opening",&[book(1,vec![line(1000,true,1000),line(1200,true,raw*10),line(3000,false,1000+raw*10)]),book(2,vec![line(1000,true,1000),line(3000,false,1000)])]).unwrap();c
 }
 fn plan()->Plan{Plan{firm:1,household:2,employed:5,max_batches:10,demand:20,price:50,recipe:Recipe{input_per_batch:2,output_per_batch:2,batches_per_worker:2,wage_per_batch:10}}}
 #[test]fn integrated_cycle(){
  let mut c=setup(20);let p=plan();let o=run(&mut c,"tick1",p).unwrap();
  assert_eq!(o,Outcome{batches:10,output:20,sold:20,price:50,wages:100,material_cost:200,cost_sold:300,revenue:1000,replay:false});
  assert_eq!((cash(&c,1).unwrap(),cash(&c,2).unwrap()),(1900,100));
  assert_eq!(stock(&c,1,1).unwrap(),(0,0));assert_eq!(stock(&c,1,2).unwrap(),(0,0));
  assert_eq!(run(&mut c,"tick1",p).unwrap(),Outcome{replay:true,..o});
  assert!(run(&mut c,"tick1",Plan{demand:19,..p}).is_err());
  assert_eq!(cash(&c,1).unwrap(),1900);
 }
 #[test]fn shortage_and_unsold(){
  let mut c=setup(6);let p=Plan{demand:2,..plan()};let o=run(&mut c,"tick1",p).unwrap();
  assert_eq!((o.batches,o.output,o.sold,o.cost_sold),(3,6,2,30));
  assert_eq!(stock(&c,1,2).unwrap(),(4,60));reconcile(&c,1).unwrap();
 }
 #[test]fn rejection_atomic(){
  let mut c=setup(20);assert!(run(&mut c,"bad",Plan{employed:6,..plan()}).is_err());
  assert_eq!(cash(&c,1).unwrap(),1000);assert_eq!(stock(&c,1,1).unwrap(),(20,200));
  assert_eq!(c.query_row("SELECT COUNT(*) FROM production_receipt",[],|r|r.get::<_,i64>(0)).unwrap(),0);
 }
 #[test]fn late_failure_rolls_back_wages(){
  let mut c=setup(20);
  c.execute_batch("CREATE TRIGGER reject_receipt BEFORE INSERT ON production_receipt BEGIN SELECT RAISE(ABORT,'test failure'); END;").unwrap();
  assert!(run(&mut c,"late",plan()).is_err());
  assert_eq!((cash(&c,1).unwrap(),cash(&c,2).unwrap()),(1000,1000));
  assert_eq!(stock(&c,1,1).unwrap(),(20,200));
  assert_eq!(c.query_row("SELECT COUNT(*) FROM finance_events",[],|r|r.get::<_,i64>(0)).unwrap(),1);
 }
}
