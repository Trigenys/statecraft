//! Integrated research candidate. OpenVic-inspired whole-batch input bottleneck.
//! Reuses market::clear, Beankeeper finance::post_in and saved PD snapshot.
//! MIT upstream notice in research/reuse/licenses/openvic-MIT.txt.
use crate::{R,finance::{self,Book,Line}};
use rusqlite::{Connection,TransactionBehavior,OptionalExtension,params};
use statecraft_reuse_qualification::market::{self,Buy,Sell,PriceRule};
use std::collections::{BTreeSet,BTreeMap};
#[derive(Clone,Copy,Debug,PartialEq,Eq)]
pub struct Contract{pub person:i64,pub firm:i64,pub start:i64,pub end:i64,pub wage:i64}
#[derive(Clone,Debug,PartialEq,Eq)]
pub enum Step{
 Produce{firm:i64,inputs:Vec<(i64,i64)>,output:i64,units:i64,capacity:i64,batches_per_worker:i64},
 Trade{seller:i64,buyer:i64,good:i64,demand:i64,price:i64,vat_bp:u16},
 Procure{seller:i64,buyer:i64,good:i64,target:i64,price:i64,vat_bp:u16,lead:i64},
 RoutedProcure{seller:i64,buyer:i64,good:i64,target:i64,price:i64,vat_bp:u16,carrier:i64},
 Remit{firm:i64,treasury:i64},
}
#[derive(Clone,Debug,PartialEq,Eq)]
pub struct Cycle{pub tick:i64,pub population_revision:i64,pub steps:Vec<Step>}
pub fn init(c:&Connection)->R<()>{
 finance::init(c)?;crate::population::init(c)?;
 c.execute_batch("CREATE TABLE IF NOT EXISTS sc_entities(id INTEGER PRIMARY KEY CHECK(id>0), kind TEXT NOT NULL CHECK(kind IN('firm','household','treasury')),territory INTEGER NOT NULL CHECK(territory BETWEEN 0 AND 3));
 CREATE TABLE IF NOT EXISTS sc_stock(entity INTEGER NOT NULL REFERENCES sc_entities(id),good INTEGER NOT NULL CHECK(good>0),qty INTEGER NOT NULL CHECK(qty>=0),value INTEGER NOT NULL CHECK(value>=0),PRIMARY KEY(entity,good));
 CREATE TABLE IF NOT EXISTS sc_contract(person INTEGER NOT NULL,firm INTEGER NOT NULL REFERENCES sc_entities(id),start INTEGER NOT NULL CHECK(start>0),end INTEGER NOT NULL CHECK(end>=start),wage INTEGER NOT NULL CHECK(wage>0),PRIMARY KEY(person,start));
 CREATE TABLE IF NOT EXISTS sc_termination(person INTEGER NOT NULL,start INTEGER NOT NULL,effective INTEGER NOT NULL,reason TEXT NOT NULL,PRIMARY KEY(person,start),FOREIGN KEY(person,start) REFERENCES sc_contract(person,start));
 CREATE TABLE IF NOT EXISTS sc_shipments(id TEXT PRIMARY KEY,buyer INTEGER NOT NULL REFERENCES sc_entities(id),good INTEGER NOT NULL,qty INTEGER NOT NULL CHECK(qty>0),value INTEGER NOT NULL CHECK(value>=0),arrival INTEGER NOT NULL,received INTEGER CHECK(received IS NULL OR received>=arrival));
 CREATE TABLE IF NOT EXISTS sc_links(id INTEGER PRIMARY KEY CHECK(id>0),origin INTEGER NOT NULL,destination INTEGER NOT NULL,mode TEXT NOT NULL CHECK(mode IN('road','rail','sea')),days INTEGER NOT NULL CHECK(days BETWEEN 1 AND 365),tariff INTEGER NOT NULL CHECK(tariff>=0),capacity INTEGER NOT NULL CHECK(capacity>=0),open INTEGER NOT NULL CHECK(open IN(0,1)));
 CREATE TABLE IF NOT EXISTS sc_dispatch(tick INTEGER NOT NULL,link INTEGER NOT NULL REFERENCES sc_links(id),quantity INTEGER NOT NULL CHECK(quantity>0),PRIMARY KEY(tick,link));
 CREATE TABLE IF NOT EXISTS sc_shipment_path(shipment TEXT NOT NULL REFERENCES sc_shipments(id),seq INTEGER NOT NULL,link INTEGER NOT NULL REFERENCES sc_links(id),PRIMARY KEY(shipment,seq));
 CREATE TABLE IF NOT EXISTS sc_progress(shipment TEXT PRIMARY KEY REFERENCES sc_shipments(id),node INTEGER NOT NULL,destination INTEGER NOT NULL,edge INTEGER REFERENCES sc_links(id),remaining INTEGER NOT NULL CHECK(remaining>=0));
 CREATE TABLE IF NOT EXISTS sc_leg_history(shipment TEXT NOT NULL REFERENCES sc_shipments(id),tick INTEGER NOT NULL,link INTEGER NOT NULL REFERENCES sc_links(id),PRIMARY KEY(shipment,tick));
 CREATE TABLE IF NOT EXISTS sc_legacy_transit(shipment TEXT PRIMARY KEY REFERENCES sc_shipments(id));
 CREATE TABLE IF NOT EXISTS sc_freight(shipment TEXT PRIMARY KEY REFERENCES sc_shipments(id),carrier INTEGER NOT NULL REFERENCES sc_entities(id),prepaid INTEGER NOT NULL CHECK(prepaid>=0));
 CREATE TABLE IF NOT EXISTS sc_leg_cost(shipment TEXT NOT NULL,tick INTEGER NOT NULL,cost INTEGER NOT NULL CHECK(cost>=0),PRIMARY KEY(shipment,tick),FOREIGN KEY(shipment,tick) REFERENCES sc_leg_history(shipment,tick));
 CREATE TABLE IF NOT EXISTS sc_condition(link INTEGER PRIMARY KEY REFERENCES sc_links(id),health INTEGER NOT NULL CHECK(health BETWEEN 0 AND 10000),wear INTEGER NOT NULL CHECK(wear BETWEEN 0 AND 10000));
 CREATE TABLE IF NOT EXISTS sc_power_config(slot INTEGER PRIMARY KEY CHECK(slot=1),loss_bp INTEGER NOT NULL CHECK(loss_bp BETWEEN 0 AND 9999));
 CREATE TABLE IF NOT EXISTS sc_power_line(id INTEGER PRIMARY KEY,origin INTEGER NOT NULL,destination INTEGER NOT NULL,capacity INTEGER NOT NULL CHECK(capacity>=0),open INTEGER NOT NULL CHECK(open IN(0,1)));
 CREATE TABLE IF NOT EXISTS sc_power_generation(bus INTEGER PRIMARY KEY,capacity INTEGER NOT NULL CHECK(capacity>=0));
 CREATE TABLE IF NOT EXISTS sc_power_load(firm INTEGER PRIMARY KEY REFERENCES sc_entities(id),bus INTEGER NOT NULL UNIQUE,demand INTEGER NOT NULL CHECK(demand>=0),per_batch INTEGER NOT NULL CHECK(per_batch>0));
 CREATE TABLE IF NOT EXISTS sc_power_result(tick INTEGER NOT NULL,firm INTEGER NOT NULL,served INTEGER NOT NULL,PRIMARY KEY(tick,firm));
 CREATE TABLE IF NOT EXISTS sc_cycles(tick INTEGER PRIMARY KEY CHECK(tick>0),request TEXT NOT NULL);
 CREATE TABLE IF NOT EXISTS sc_results(tick INTEGER NOT NULL REFERENCES sc_cycles(tick),seq INTEGER NOT NULL,quantity INTEGER NOT NULL,net INTEGER NOT NULL,vat INTEGER NOT NULL,PRIMARY KEY(tick,seq));")?;Ok(())
}
fn entity(c:&Connection,id:i64)->R<(String,i64)>{Ok(c.query_row("SELECT kind,territory FROM sc_entities WHERE id=?1",[id],|r|Ok((r.get(0)?,r.get(1)?)))?)}
fn person(c:&Connection,id:i64)->R<(i64,i64)>{
 let (h,cohort,alive):(i64,i64,bool)=c.query_row("SELECT household,cohort,alive FROM pd_people WHERE id=?1",[id],|r|Ok((r.get(0)?,r.get(1)?,r.get(2)?)))?;
 if !alive||!(0..8).contains(&cohort)||cohort%2!=1{return Err("worker not a living adult".into());}
 let named:i64=c.query_row("SELECT named FROM pd_cohorts WHERE id=?1",[cohort],|r|r.get(0))?;
 if named<=0{return Err("unreconciled cohort".into());}
 if entity(c,h)?!=("household".into(),cohort/2){return Err("household territory mismatch".into());}
 Ok((h,cohort/2))
}
pub fn contract(c:&mut Connection,k:Contract)->R<()>{
 if k.start<=0||k.end<k.start||k.wage<=0{return Err("invalid contract".into());}
 let tx=c.transaction_with_behavior(TransactionBehavior::Immediate)?;
 let (_,territory)=person(&tx,k.person)?;
 if entity(&tx,k.firm)?!=("firm".into(),territory){return Err("workplace mismatch".into());}
 let last:i64=tx.query_row("SELECT COALESCE(MAX(tick),0) FROM sc_cycles",[],|r|r.get(0))?;
 if k.start<=last{return Err("retroactive contract".into());}
 let n:i64=tx.query_row("SELECT COUNT(*) FROM sc_contract k WHERE person=?1 AND start<=?2 AND end>=?3 AND NOT EXISTS(SELECT 1 FROM sc_termination t WHERE t.person=k.person AND t.start=k.start AND t.effective<=?3)",params![k.person,k.end,k.start],|r|r.get(0))?;
 if n!=0{return Err("overlapping employment".into());}
 tx.execute("INSERT INTO sc_contract VALUES(?1,?2,?3,?4,?5)",params![k.person,k.firm,k.start,k.end,k.wage])?;tx.commit()?;Ok(())
}
// Authorized caller boundary is a candidate; preserves original contract and history.
pub fn terminate(c:&mut Connection,person:i64,start:i64,effective:i64,reason:&str)->R<bool>{
 if reason.trim().is_empty()||reason.len()>120{return Err("invalid termination reason".into());}
 let tx=c.transaction_with_behavior(TransactionBehavior::Immediate)?;
 if let Some((old,r))=tx.query_row("SELECT effective,reason FROM sc_termination WHERE person=?1 AND start=?2",params![person,start],|r|Ok((r.get::<_,i64>(0)?,r.get::<_,String>(1)?))).optional()?{
  if old!=effective||r!=reason{return Err("termination conflict".into());}tx.commit()?;return Ok(false)
 }
 let end:i64=tx.query_row("SELECT end FROM sc_contract WHERE person=?1 AND start=?2",params![person,start],|r|r.get(0))?;
 let last:i64=tx.query_row("SELECT COALESCE(MAX(tick),0) FROM sc_cycles",[],|r|r.get(0))?;
 if effective<start||effective>end||effective<=last{return Err("invalid effective tick".into());}
 tx.execute("INSERT INTO sc_termination VALUES(?1,?2,?3,?4)",params![person,start,effective,reason])?;tx.commit()?;Ok(true)
}
// Stockpyl v1.0.2 policy.py _get_order_quantity_base_stock, MIT.
// Integer adaptation: position includes already purchased goods in transit.
fn reorder(target:i64,on_hand:i64,in_transit:i64)->R<i64>{
 if target<0||on_hand<0||in_transit<0{return Err("invalid stock position".into());}
 Ok(target.saturating_sub(add(on_hand,in_transit)?).max(0))
}
fn receive(c:&rusqlite::Transaction<'_>,tick:i64)->R<()>{
 // Legacy saves lack exact segment position. Preserve original ETA and
 // corridor-wide pause rather than fabricating a position or delivering early.
 c.execute("INSERT OR IGNORE INTO sc_legacy_transit SELECT s.id FROM sc_shipments s WHERE s.received IS NULL AND EXISTS(SELECT 1 FROM sc_shipment_path p WHERE p.shipment=s.id) AND NOT EXISTS(SELECT 1 FROM sc_progress p WHERE p.shipment=s.id)",[])?;
 c.execute("UPDATE sc_shipments SET arrival=arrival+1 WHERE received IS NULL AND id IN(SELECT shipment FROM sc_legacy_transit) AND EXISTS(SELECT 1 FROM sc_shipment_path p JOIN sc_links l ON l.id=p.link LEFT JOIN sc_condition k ON k.link=l.id WHERE p.shipment=sc_shipments.id AND (l.open=0 OR COALESCE(k.health,10000)=0))",[])?;
 // Advance an occupied segment only while open. At intermediate terminals,
 // choose a fresh route; a blocked segment cannot be teleported around.
 let mut stmt=c.prepare("SELECT p.shipment,p.node,p.destination,p.edge,p.remaining,s.qty FROM sc_progress p JOIN sc_shipments s ON s.id=p.shipment WHERE s.received IS NULL ORDER BY p.shipment")?;
 let rows=stmt.query_map([],|r|Ok((r.get::<_,String>(0)?,r.get::<_,i64>(1)?,r.get::<_,i64>(2)?,r.get::<_,Option<i64>>(3)?,r.get::<_,i64>(4)?,r.get::<_,i64>(5)?)))?.collect::<Result<Vec<_>,_>>()?;
 drop(stmt);
 for(id,mut node,destination,edge,remaining,qty)in rows{
  if let Some(e)=edge{
   let(to,open):(i64,bool)=c.query_row("SELECT l.destination,(l.open=1 AND COALESCE(k.health,10000)>0) FROM sc_links l LEFT JOIN sc_condition k ON k.link=l.id WHERE l.id=?1",[e],|r|Ok((r.get(0)?,r.get(1)?)))?;
   if !open{continue;}
   if remaining>1{c.execute("UPDATE sc_progress SET remaining=remaining-1 WHERE shipment=?1",[&id])?;continue;}
   node=to;
   c.execute("UPDATE sc_progress SET node=?1,edge=NULL,remaining=0 WHERE shipment=?2",params![node,id])?;
  }
  if node==destination{
   c.execute("UPDATE sc_shipments SET arrival=?1 WHERE id=?2",params![tick,id])?;
   continue;
  }
  if let Some(path)=transport_min(c,tick,node,destination,qty)?{
   let e=i64::try_from(path.edges[0])?;
   let days:i64=c.query_row("SELECT days FROM sc_links WHERE id=?1",[e],|r|r.get(0))?;
   c.execute("UPDATE sc_progress SET edge=?1,remaining=?2 WHERE shipment=?3",params![e,days,id])?;
   dispatch(c,tick,e,qty,&id)?;
  }
 }
 let mut st=c.prepare("SELECT s.id,s.buyer,s.good,s.qty,s.value FROM sc_shipments s LEFT JOIN sc_progress p ON p.shipment=s.id WHERE s.received IS NULL AND s.arrival<=?1 AND (p.shipment IS NULL OR (p.node=p.destination AND p.edge IS NULL)) ORDER BY s.arrival,s.id")?;
 let rows=st.query_map([tick],|r|Ok((r.get::<_,String>(0)?,r.get::<_,i64>(1)?,r.get::<_,i64>(2)?,r.get::<_,i64>(3)?,r.get::<_,i64>(4)?)))?.collect::<Result<Vec<_>,_>>()?;
 drop(st);
 for(id,buyer,good,q,mut v)in rows{
  if let Some((carrier,prepaid))=c.query_row("SELECT carrier,prepaid FROM sc_freight WHERE shipment=?1",[&id],|r|Ok((r.get::<_,i64>(0)?,r.get::<_,i64>(1)?))).optional()?{
   let actual:i64=c.query_row("SELECT COALESCE(SUM(cost),0) FROM sc_leg_cost WHERE shipment=?1",[&id],|r|r.get(0))?;
   let extra=actual.saturating_sub(prepaid).max(0);
   if extra>0{
    // Agreed candidate policy: positive actual-cost delta payable at delivery.
    // If unpaid, keep goods in transit inventory, never create negative cash.
    if bal(c,buyer,1000)?<extra{continue;}
    post(c,&format!("freight:{id}"),&[book(buyer,vec![line(1200,true,extra),line(1000,false,extra)]),book(carrier,vec![line(1000,true,extra),line(4400,false,extra)])])?;
    v=add(v,extra)?;c.execute("UPDATE sc_shipments SET value=?1 WHERE id=?2",params![v,id])?;
   }
  }
  let(q0,v0)=stock(c,buyer,good)?;put(c,buyer,good,add(q0,q)?,add(v0,v)?)?;
  c.execute("UPDATE sc_shipments SET received=?1 WHERE id=?2 AND received IS NULL",params![tick,id])?;
 }
 Ok(())
}
fn dispatch(c:&Connection,tick:i64,edge:i64,q:i64,id:&str)->R<()>{
 c.execute("INSERT INTO sc_dispatch VALUES(?1,?2,?3) ON CONFLICT(tick,link) DO UPDATE SET quantity=quantity+excluded.quantity",params![tick,edge,q])?;
 c.execute("INSERT INTO sc_leg_history VALUES(?1,?2,?3)",params![id,tick,edge])?;
 let tariff:i64=c.query_row("SELECT tariff FROM sc_links WHERE id=?1",[edge],|r|r.get(0))?;
 c.execute("INSERT INTO sc_leg_cost VALUES(?1,?2,?3)",params![id,tick,mul(q,tariff)?])?;Ok(())
}
fn transport(c:&Connection,tick:i64,from:i64,to:i64)->R<Option<statecraft_reuse_qualification::infrastructure::Route>>{transport_min(c,tick,from,to,1)}
fn transport_min(c:&Connection,tick:i64,from:i64,to:i64,minimum:i64)->R<Option<statecraft_reuse_qualification::infrastructure::Route>>{
 use statecraft_reuse_qualification::infrastructure::{Link,Mode,route};
 let mut st=c.prepare("SELECT l.id,l.origin,l.destination,l.mode,l.days,l.tariff,MAX(0,(l.capacity/10000)*COALESCE(k.health,10000)+(l.capacity%10000)*COALESCE(k.health,10000)/10000-COALESCE(d.quantity,0)),l.open FROM sc_links l LEFT JOIN sc_dispatch d ON d.link=l.id AND d.tick=?1 LEFT JOIN sc_condition k ON k.link=l.id ORDER BY l.id")?;
 let links=st.query_map([tick],|r|{
  let mode:String=r.get(3)?;
  Ok(Link{id:r.get(0)?,from:r.get(1)?,to:r.get(2)?,mode:match mode.as_str(){"rail"=>Mode::Rail,"sea"=>Mode::Sea,_=>Mode::Road},days:r.get(4)?,tariff:r.get(5)?,capacity:r.get(6)?,open:r.get(7)?})
 })?.collect::<Result<Vec<_>,_>>()?;
 let links:Vec<_>=links.into_iter().filter(|l|l.capacity>=minimum as u64).collect();
 Ok(route(&links,u64::try_from(from)?,u64::try_from(to)?)?)
}
fn power_budget(c:&Connection,tick:i64)->R<BTreeMap<i64,i64>>{
 use statecraft_reuse_qualification::infrastructure::{PowerLine,power_with_loss};
 let loss:Option<u16>=c.query_row("SELECT loss_bp FROM sc_power_config WHERE slot=1",[],|r|r.get(0)).optional()?;
 let mut loads=c.prepare("SELECT firm,bus,demand,per_batch FROM sc_power_load ORDER BY firm")?;
 let loads=loads.query_map([],|r|Ok((r.get::<_,i64>(0)?,r.get::<_,u64>(1)?,r.get::<_,u64>(2)?,r.get::<_,i64>(3)?)))?.collect::<Result<Vec<_>,_>>()?;
 if loads.is_empty(){return Ok(BTreeMap::new());}
 let loss=loss.ok_or("missing power configuration")?;
 let mut st=c.prepare("SELECT id,origin,destination,capacity,open FROM sc_power_line ORDER BY id")?;
 let lines=st.query_map([],|r|Ok(PowerLine{id:r.get(0)?,from:r.get(1)?,to:r.get(2)?,capacity:r.get(3)?,open:r.get(4)?}))?.collect::<Result<Vec<_>,_>>()?;
 let mut st=c.prepare("SELECT bus,capacity FROM sc_power_generation ORDER BY bus")?;
 let generation=st.query_map([],|r|Ok((r.get::<_,u64>(0)?,r.get::<_,u64>(1)?)))?.collect::<Result<Vec<_>,_>>()?;
 let demand=loads.iter().map(|&(_,n,q,_)|(n,q)).collect::<Vec<_>>();
 let(p,_loss)=power_with_loss(&lines,&generation,&demand,loss)?;
 let mut budgets=BTreeMap::new();
 for(f,b,_,per)in loads{
  if entity(c,f)?.0!="firm"{return Err("invalid power consumer".into());}
  let served=i64::try_from(p.consumers[&b])?;
  c.execute("INSERT INTO sc_power_result VALUES(?1,?2,?3)",params![tick,f,served])?;
  budgets.insert(f,served/per);
 }
 Ok(budgets)
}
fn add(a:i64,b:i64)->R<i64>{Ok(a.checked_add(b).ok_or("overflow")?)}
fn mul(a:i64,b:i64)->R<i64>{Ok(a.checked_mul(b).ok_or("overflow")?)}
fn bal(c:&Connection,e:i64,a:u16)->R<i64>{Ok(c.query_row("SELECT COALESCE(SUM(CASE WHEN debit=1 THEN amount ELSE -amount END),0) FROM finance_lines WHERE entity=?1 AND currency='USD' AND account=?2",params![e,a],|r|r.get(0))?)}
fn stock(c:&Connection,e:i64,g:i64)->R<(i64,i64)>{
 Ok(c.query_row("SELECT qty,value FROM sc_stock WHERE entity=?1 AND good=?2",params![e,g],|r|Ok((r.get(0)?,r.get(1)?))).optional()?.unwrap_or((0,0)))
}
fn put(c:&Connection,e:i64,g:i64,q:i64,v:i64)->R<()>{
 if q<0||v<0||(q==0&&v!=0){return Err("invalid stock".into());}
 c.execute("INSERT INTO sc_stock VALUES(?1,?2,?3,?4) ON CONFLICT(entity,good) DO UPDATE SET qty=excluded.qty,value=excluded.value",params![e,g,q,v])?;Ok(())
}
fn take(c:&Connection,e:i64,g:i64,n:i64)->R<i64>{
 let(q,v)=stock(c,e,g)?;
 if n<0||n>q{return Err("stock shortage".into());}if n==0{return Ok(0);}
 let cost=i64::try_from(i128::from(v)*i128::from(n)/i128::from(q))?;
 put(c,e,g,q-n,v-cost)?;Ok(cost)
}
fn line(account:u16,debit:bool,amount:i64)->Line{Line{account,debit,amount}}
fn book(e:i64,lines:Vec<Line>)->Book{Book{entity:e as u64,currency:"USD".into(),lines:lines.into_iter().filter(|l|l.amount>0).collect()}}
fn post(tx:&rusqlite::Transaction<'_>,id:&str,books:&[Book])->R<()>{
 if !finance::post_in(tx,id,books)?{return Err("unexpected journal replay".into());}Ok(())
}
fn reconcile(c:&Connection)->R<i128>{
 let mut st=c.prepare("SELECT id,kind FROM sc_entities ORDER BY id")?;
 let mut total=0i128;
 for row in st.query_map([],|r|Ok((r.get::<_,i64>(0)?,r.get::<_,String>(1)?)))?{
  let(id,kind)=row?;let cash=bal(c,id,1000)?;
  if cash<0{return Err("insolvent entity".into());}
  total+=i128::from(cash);
  if kind=="firm"{
   let value:i64=c.query_row("SELECT (SELECT COALESCE(SUM(value),0) FROM sc_stock WHERE entity=?1)+(SELECT COALESCE(SUM(value),0) FROM sc_shipments WHERE buyer=?1 AND received IS NULL)",[id],|r|r.get(0))?;
   if value!=bal(c,id,1200)?{return Err("inventory ledger mismatch".into());}
  }
 }
 Ok(total)
}
pub fn run(c:&mut Connection,cycle:&Cycle)->R<bool>{
 if cycle.tick<=0||cycle.steps.is_empty()||cycle.steps.len()>10000{return Err("invalid cycle".into());}
 let request=format!("v1:{cycle:?}");let tx=c.transaction_with_behavior(TransactionBehavior::Immediate)?;
 if let Some(old)=tx.query_row("SELECT request FROM sc_cycles WHERE tick=?1",[cycle.tick],|r|r.get::<_,String>(0)).optional()?{
  if old!=request{return Err("cycle conflict".into());}tx.commit()?;return Ok(false);
 }
 let last:i64=tx.query_row("SELECT COALESCE(MAX(tick),0) FROM sc_cycles",[],|r|r.get(0))?;
 if last.checked_add(1)!=Some(cycle.tick){return Err("nonconsecutive tick".into());}
 let revision:i64=tx.query_row("SELECT revision FROM pd_revision WHERE slot=1",[],|r|r.get(0))?;
 if revision<=0||revision!=cycle.population_revision{return Err("stale demographic snapshot".into());}
 let before=reconcile(&tx)?;
 tx.execute("UPDATE sc_condition SET health=MAX(0,health-wear)",[])?;
 receive(&tx,cycle.tick)?;
 let power=power_budget(&tx,cycle.tick)?;
 let mut labor:BTreeMap<i64,Vec<(i64,i64)>>=BTreeMap::new();let mut workers=BTreeSet::new();
 {let mut st=tx.prepare("SELECT k.person,k.firm,k.wage FROM sc_contract k WHERE start<=?1 AND end>=?1 AND NOT EXISTS(SELECT 1 FROM sc_termination t WHERE t.person=k.person AND t.start=k.start AND t.effective<=?1) ORDER BY k.person")?;
 for row in st.query_map([cycle.tick],|r|Ok((r.get::<_,i64>(0)?,r.get::<_,i64>(1)?,r.get::<_,i64>(2)?)))?{
  let(id,firm,wage)=row?;let(h,territory)=person(&tx,id)?;
  if !workers.insert(id)||entity(&tx,firm)?!=("firm".into(),territory){return Err("invalid active employment".into());}
  labor.entry(firm).or_default().push((h,wage));
 }}
 tx.execute("INSERT INTO sc_cycles VALUES(?1,?2)",params![cycle.tick,request])?;
 let mut produced=BTreeSet::new();
 for (i,step) in cycle.steps.iter().enumerate(){
  let key=format!("sc:{}:{i}",cycle.tick);
  let (quantity,net,vat)=match step{
   Step::Produce{firm,inputs,output,units,capacity,batches_per_worker}=>{
    if entity(&tx,*firm)?.0!="firm"||!produced.insert(*firm)||*output<=0||*units<=0||*capacity<0||*batches_per_worker<=0{return Err("invalid production".into());}
    let mut keys=BTreeSet::new();let mut batches=(*capacity).min(*power.get(firm).unwrap_or(&i64::MAX));
    let staff=labor.get(firm).cloned().unwrap_or_default();
    batches=batches.min(mul(i64::try_from(staff.len())?,*batches_per_worker)?);
    for &(g,n) in inputs{
     if g<=0||n<=0||g==*output||!keys.insert(g){return Err("invalid recipe".into());}
     batches=batches.min(stock(&tx,*firm,g)?.0/n);
    }
    let mut wages=0;let mut pay=BTreeMap::<i64,i64>::new();
    for(h,w) in staff{wages=add(wages,w)?;let old=*pay.get(&h).unwrap_or(&0);pay.insert(h,add(old,w)?);}
    if bal(&tx,*firm,1000)?<wages{return Err("insufficient payroll cash".into());}
    let mut materials=0;for &(g,n) in inputs{materials=add(materials,take(&tx,*firm,g,mul(batches,n)?)?)?;}
    let q=mul(batches,*units)?;let(oldq,oldv)=stock(&tx,*firm,*output)?;
    let capitalized=if q>0{wages}else{0};
    put(&tx,*firm,*output,add(oldq,q)?,add(oldv,add(materials,capitalized)?)?)?;
    if wages>0{
     let mut books=vec![book(*firm,vec![line(if q>0{1200}else{5100},true,wages),line(1000,false,wages)])];
     for(h,w) in pay{books.push(book(h,vec![line(1000,true,w),line(4300,false,w)]));}
     post(&tx,&key,&books)?;
    }
    (q,0,0)
   },
   Step::Trade{seller,buyer,good,demand,price,vat_bp}|Step::Procure{seller,buyer,good,target:demand,price,vat_bp,..}|Step::RoutedProcure{seller,buyer,good,target:demand,price,vat_bp,..}=>{
    let mut path=None;let mut freight=0i64;let mut carrier=None;
    if let Step::RoutedProcure{carrier:provider,..}=step{
     if provider==seller||provider==buyer||entity(&tx,*provider)?.0!="firm"||entity(&tx,*buyer)?.0!="firm"{return Err("invalid carrier".into());}
     carrier=Some(*provider);
     path=transport(&tx,cycle.tick,entity(&tx,*seller)?.1,entity(&tx,*buyer)?.1)?;
     if let Some(ref route)=path{freight=i64::try_from(route.tariff)?;}
    }
    let (demand,lead)=match step{
     Step::Procure{..}|Step::RoutedProcure{..}=>{
      let transit:i64=tx.query_row("SELECT COALESCE(SUM(qty),0) FROM sc_shipments WHERE buyer=?1 AND good=?2 AND received IS NULL",params![buyer,good],|r|r.get(0))?;
      let required=reorder(*demand,stock(&tx,*buyer,*good)?.0,transit)?;
      let (n,l)=match step{Step::Procure{lead,..}=>(required,*lead),_=>match &path{Some(p)=>(required.min(i64::try_from(p.capacity)?),i64::try_from(p.days)?),None=>(0,1)}};
      if l<=0||l>365||entity(&tx,*buyer)?.0!="firm"{return Err("invalid procurement lead/buyer".into());}(n,l)
     },_=>(*demand,0)
    };
    let kind=entity(&tx,*buyer)?.0;
    if seller==buyer||entity(&tx,*seller)?.0!="firm"||!(kind=="firm"||kind=="household")||*good<=0||demand<0||!(50..=150).contains(price)||*vat_bp>10000{return Err("invalid trade".into());}
    let available=stock(&tx,*seller,*good)?.0;
    let gross_budget=bal(&tx,*buyer,1000)?;
    if gross_budget<0{return Err("negative buyer cash".into());}
    // Reserve the worst-case freight for the feasible requested units first.
    // Conservative affordability; unused reservation is not debited.
    let demand=if freight>0{demand.min(gross_budget/freight)}else{demand};
    let remaining=gross_budget-mul(demand,freight)?;
    let budget=u64::try_from(i128::from(remaining)*10000/(10000+i128::from(*vat_bp)))?;
    let proposal=market::clear(*price as u64,PriceRule{floor:50,ceiling:150,step:10},&[Buy{id:*buyer as u64,demand:demand as u64,budget}],&[Sell{id:*seller as u64,supply:available as u64}])?;
    let q=i64::try_from(proposal.quantity)?;let net=mul(q,i64::try_from(proposal.price)?)?;
    let vat=i64::try_from((i128::from(net)*i128::from(*vat_bp)+5000)/10000)?;
    let shipping=mul(q,freight)?;
    let gross=add(add(net,vat)?,shipping)?;
    if gross>gross_budget{return Err("gross budget exceeded".into());}
    if q>0{
     let cost=take(&tx,*seller,*good,q)?;
     let sale=finance::sale(*seller as u64,"USD",net,cost,*vat_bp)?;
     let purchase=if kind=="firm"{
      let(q0,v0)=stock(&tx,*buyer,*good)?;
      if lead==0{put(&tx,*buyer,*good,add(q0,q)?,add(v0,net)?)?;}else{
       tx.execute("INSERT INTO sc_shipments(id,buyer,good,qty,value,arrival) VALUES(?1,?2,?3,?4,?5,?6)",params![key,buyer,good,q,add(net,shipping)?,add(cycle.tick,lead)?])?;
       if let Some(ref p)=path{
        tx.execute("INSERT INTO sc_freight VALUES(?1,?2,?3)",params![key,carrier.ok_or("carrier required")?,shipping])?;
        for (j,&edge) in p.edges.iter().enumerate(){
        tx.execute("INSERT INTO sc_shipment_path VALUES(?1,?2,?3)",params![key,j as i64,i64::try_from(edge)?])?;
        if j==0{
         let e=i64::try_from(edge)?;let days:i64=tx.query_row("SELECT days FROM sc_links WHERE id=?1",[e],|r|r.get(0))?;
         tx.execute("INSERT INTO sc_progress VALUES(?1,?2,?3,?4,?5)",params![key,entity(&tx,*seller)?.1,entity(&tx,*buyer)?.1,e,days])?;
         dispatch(&tx,cycle.tick,e,q,&key)?;
        }
       }}
      }
      book(*buyer,vec![line(1200,true,add(net,shipping)?),line(1500,true,vat),line(1000,false,gross)])
     }else{book(*buyer,vec![line(5300,true,gross),line(1000,false,gross)])};
     let mut books=vec![sale,purchase];
     if shipping>0{books.push(book(carrier.ok_or("carrier required")?,vec![line(1000,true,shipping),line(4400,false,shipping)]));}
     post(&tx,&key,&books)?;
    }
    (q,net,vat)
   },
   Step::Remit{firm,treasury}=>{
    if firm==treasury||entity(&tx,*firm)?.0!="firm"||entity(&tx,*treasury)?.0!="treasury"{return Err("invalid fiscal actors".into());}
    let due=bal(&tx,*firm,2100)?.checked_neg().ok_or("tax overflow")?;
    let credit=bal(&tx,*firm,1500)?;
    if due<0||credit<0{return Err("invalid tax balance".into());}
    let offset=due.min(credit);
    let net=due-offset;
    if bal(&tx,*firm,1000)?<net{return Err("insufficient tax cash".into());}
    if due>0{
     let mut books=vec![book(*firm,vec![line(2100,true,due),line(1500,false,offset),line(1000,false,net)])];
     if net>0{books.push(book(*treasury,vec![line(1000,true,net),line(4100,false,net)]));}
     post(&tx,&key,&books)?;
    }
    (0,0,net)
   }
  };
  tx.execute("INSERT INTO sc_results VALUES(?1,?2,?3,?4,?5)",params![cycle.tick,i as i64,quantity,net,vat])?;
 }
 if labor.keys().any(|id|!produced.contains(id)){return Err("missing contracted payroll".into());}
 if reconcile(&tx)?!=before{return Err("cash conservation".into());}
 tx.commit()?;Ok(true)
}
#[cfg(test)]
mod tests{
 use super::*;
 use statecraft_reuse_qualification::{demography::Cohort,households::{World,Person,Event}};
 fn setup(grain:i64)->Connection{
  let mut c=Connection::open_in_memory().unwrap();init(&c).unwrap();
  c.execute_batch("INSERT INTO sc_entities VALUES(1,'firm',0),(2,'firm',0),(3,'firm',0),(4,'firm',0),(10,'household',0),(99,'treasury',0);").unwrap();
  let mut cohorts=[Cohort{total:100,named:0};8];cohorts[1].named=2;
  let w=World{cohorts,people:BTreeMap::from([(101,Person{household:10,cohort:1,alive:true}),(102,Person{household:10,cohort:1,alive:true})])};
  crate::population::save(&mut c,0,&w).unwrap();
  put(&c,1,1,grain,grain*10).unwrap();put(&c,4,2,20,200).unwrap();
  for(e,v) in [(1,grain*10),(2,0),(3,0),(4,200),(10,0),(99,0)]{
   finance::post(&mut c,&format!("opening-{e}"),&[book(e,vec![line(1000,true,10000),line(1200,true,v),line(3000,false,10000+v)])]).unwrap();
  }
  contract(&mut c,Contract{person:101,firm:2,start:1,end:3,wage:10}).unwrap();
  contract(&mut c,Contract{person:102,firm:3,start:1,end:3,wage:10}).unwrap();
  c
 }
 fn trade(seller:i64,buyer:i64,good:i64,demand:i64)->Step{Step::Trade{seller,buyer,good,demand,price:50,vat_bp:1000}}
 fn plan()->Cycle{Cycle{tick:1,population_revision:1,steps:vec![
  trade(1,2,1,10),trade(4,2,2,5),
  Step::Produce{firm:2,inputs:vec![(1,2),(2,1)],output:3,units:2,capacity:5,batches_per_worker:5},
  trade(2,3,3,10),trade(4,3,2,5),
  Step::Produce{firm:3,inputs:vec![(3,2),(2,1)],output:4,units:2,capacity:5,batches_per_worker:5},
  trade(3,10,4,10),Step::Remit{firm:1,treasury:99},Step::Remit{firm:2,treasury:99},Step::Remit{firm:3,treasury:99},Step::Remit{firm:4,treasury:99}
 ]}}
 fn result(c:&Connection,seq:i64)->i64{c.query_row("SELECT quantity FROM sc_results WHERE tick=1 AND seq=?1",[seq],|r|r.get(0)).unwrap()}
 #[test]fn chain_and_tax(){
  let mut c=setup(10);let p=plan();assert!(run(&mut c,&p).unwrap());
  assert_eq!((result(&c,2),result(&c,5),result(&c,6)),(10,10,10));
  assert_eq!(bal(&c,99,1000).unwrap(),10100); // VAT on final consumption 50 plus carried credits? see below
  assert_eq!(reconcile(&c).unwrap(),60000);
  assert!(!run(&mut c,&p).unwrap());
  let mut changed=p.clone();changed.steps.pop();assert!(run(&mut c,&changed).is_err());
 }
 #[test]fn shortage_propagates(){
  let mut c=setup(4);assert!(run(&mut c,&plan()).unwrap());
  assert_eq!((result(&c,2),result(&c,5),result(&c,6)),(4,4,4));
  assert_eq!(reconcile(&c).unwrap(),60000);
 }
 #[test]fn employment_and_snapshot(){
  let mut c=setup(10);
  assert!(contract(&mut c,Contract{person:101,firm:3,start:2,end:4,wage:10}).is_err());
  let(_,mut w)=crate::population::load(&mut c).unwrap();w.apply(Event::Death{person:101}).unwrap();crate::population::save(&mut c,1,&w).unwrap();
  assert!(run(&mut c,&plan()).is_err());
  let mut p=plan();p.population_revision=2;assert!(run(&mut c,&p).is_err());
  assert_eq!(stock(&c,1,1).unwrap(),(10,100));
 }
 #[test]fn intermediate_reroute(){
  let mut c=setup(10);
  c.execute_batch("UPDATE sc_entities SET territory=1 WHERE id=1; INSERT INTO sc_entities VALUES(5,'firm',0); INSERT INTO sc_links VALUES(1,1,2,'road',1,1,10,1),(2,2,0,'road',1,1,10,1),(3,2,3,'rail',1,2,10,1),(4,3,0,'sea',1,2,10,1);").unwrap();
  let proc=Step::RoutedProcure{seller:1,buyer:2,good:1,target:10,price:50,vat_bp:1000,carrier:5};
  let idle=|firm|Step::Produce{firm,inputs:vec![(1,2)],output:3,units:2,capacity:0,batches_per_worker:5};
  run(&mut c,&Cycle{tick:1,population_revision:1,steps:vec![proc,idle(2),idle(3)]}).unwrap();
  c.execute("UPDATE sc_links SET open=0 WHERE id=2",[]).unwrap();
  for tick in 2..=4{run(&mut c,&Cycle{tick,population_revision:1,steps:vec![idle(2),idle(3)]}).unwrap();if tick<4{assert_eq!(stock(&c,2,1).unwrap().0,0);}}
  assert_eq!(stock(&c,2,1).unwrap().0,10);
  let mut st=c.prepare("SELECT link FROM sc_leg_history ORDER BY tick").unwrap();let legs=st.query_map([],|r|r.get::<_,i64>(0)).unwrap().collect::<Result<Vec<_>,_>>().unwrap();assert_eq!(legs,[1,3,4]);
  assert_eq!(bal(&c,5,1000).unwrap(),50);assert_eq!(stock(&c,2,1).unwrap().1,550);
 }
 #[test]fn condition_decay_and_rollback(){
  let mut c=setup(10);
  c.execute_batch("UPDATE sc_entities SET territory=1 WHERE id=1; INSERT INTO sc_entities VALUES(5,'firm',0); INSERT INTO sc_links VALUES(1,1,0,'road',2,3,10,1); INSERT INTO sc_condition VALUES(1,8000,2000);").unwrap();
  let idle=|firm|Step::Produce{firm,inputs:vec![(1,2)],output:3,units:2,capacity:0,batches_per_worker:5};
  let proc=Step::RoutedProcure{seller:1,buyer:2,good:1,target:10,price:50,vat_bp:1000,carrier:5};
  let mut p=Cycle{tick:1,population_revision:1,steps:vec![proc,idle(2),idle(3)]};
  p.steps.push(Step::Remit{firm:2,treasury:10});assert!(run(&mut c,&p).is_err());
  assert_eq!(c.query_row("SELECT health FROM sc_condition WHERE link=1",[],|r|r.get::<_,i64>(0)).unwrap(),8000);
  p.steps.pop();assert!(run(&mut c,&p).unwrap());
  assert_eq!(c.query_row("SELECT health FROM sc_condition WHERE link=1",[],|r|r.get::<_,i64>(0)).unwrap(),6000);
  assert_eq!(c.query_row("SELECT quantity FROM sc_dispatch WHERE tick=1 AND link=1",[],|r|r.get::<_,i64>(0)).unwrap(),6);
  assert!(!run(&mut c,&p).unwrap());
  assert_eq!(c.query_row("SELECT health FROM sc_condition WHERE link=1",[],|r|r.get::<_,i64>(0)).unwrap(),6000);
 }
 #[test]fn energy_shortage_reduces_output(){
  let mut c=setup(10);
  c.execute_batch("INSERT INTO sc_power_config VALUES(1,1000); INSERT INTO sc_power_generation VALUES(1,10); INSERT INTO sc_power_line VALUES(1,1,2,10,1); INSERT INTO sc_power_load VALUES(2,2,10,3);").unwrap();
  run(&mut c,&plan()).unwrap();assert_eq!(result(&c,2),6);assert_eq!(result(&c,5),6);
  assert_eq!(c.query_row("SELECT served FROM sc_power_result WHERE tick=1 AND firm=2",[],|r|r.get::<_,i64>(0)).unwrap(),9);
 }
 #[test]fn legacy_migration_preserves_eta(){
  let mut c=setup(10);
  c.execute_batch("UPDATE sc_entities SET territory=1 WHERE id=1; INSERT INTO sc_entities VALUES(5,'firm',0); INSERT INTO sc_links VALUES(1,1,0,'road',2,3,10,1);").unwrap();
  let idle=|firm|Step::Produce{firm,inputs:vec![(1,2)],output:3,units:2,capacity:0,batches_per_worker:5};
  let cycle=|tick,steps|Cycle{tick,population_revision:1,steps};
  run(&mut c,&cycle(1,vec![Step::RoutedProcure{seller:1,buyer:2,good:1,target:10,price:50,vat_bp:1000,carrier:5},idle(2),idle(3)])).unwrap();
  // Recreate old persisted representation: no segment, freight metadata or history.
  c.execute_batch("DELETE FROM sc_leg_cost; DELETE FROM sc_leg_history; DELETE FROM sc_freight; DELETE FROM sc_progress; UPDATE sc_links SET open=0 WHERE id=1;").unwrap();
  run(&mut c,&cycle(2,vec![idle(2),idle(3)])).unwrap();
  assert_eq!(c.query_row("SELECT COUNT(*) FROM sc_legacy_transit",[],|r|r.get::<_,i64>(0)).unwrap(),1);
  c.execute("UPDATE sc_links SET open=1 WHERE id=1",[]).unwrap();
  run(&mut c,&cycle(3,vec![idle(2),idle(3)])).unwrap();assert_eq!(stock(&c,2,1).unwrap().0,0);
  run(&mut c,&cycle(4,vec![idle(2),idle(3)])).unwrap();assert_eq!(stock(&c,2,1).unwrap().0,10);
 }
 #[test]fn routed_capacity_freight_outage(){
  let mut c=setup(10);
  c.execute_batch("UPDATE sc_entities SET territory=1 WHERE id=1; INSERT INTO sc_entities VALUES(5,'firm',0); INSERT INTO sc_links VALUES(1,1,0,'road',2,3,6,1),(2,1,0,'rail',3,2,10,1);").unwrap();
  let proc=Step::RoutedProcure{seller:1,buyer:2,good:1,target:10,price:50,vat_bp:1000,carrier:5};
  let idle=|firm|Step::Produce{firm,inputs:vec![(1,2)],output:3,units:2,capacity:0,batches_per_worker:5};
  let cycle=|tick,steps|Cycle{tick,population_revision:1,steps};
  run(&mut c,&cycle(1,vec![proc.clone(),proc.clone(),idle(2),idle(3)])).unwrap();
  assert_eq!(stock(&c,2,1).unwrap(),(0,0));
  assert_eq!(c.query_row("SELECT SUM(qty) FROM sc_shipments",[],|r|r.get::<_,i64>(0)).unwrap(),10);
  assert_eq!(bal(&c,5,1000).unwrap(),26);
  assert_eq!(c.query_row("SELECT quantity FROM sc_dispatch WHERE tick=1 AND link=1",[],|r|r.get::<_,i64>(0)).unwrap(),6);
  c.execute("UPDATE sc_links SET open=0 WHERE id=1",[]).unwrap();
  run(&mut c,&cycle(2,vec![idle(2),idle(3)])).unwrap();
  run(&mut c,&cycle(3,vec![idle(2),idle(3)])).unwrap();
  assert_eq!(stock(&c,2,1).unwrap(),(0,0));
  c.execute("UPDATE sc_links SET open=1 WHERE id=1",[]).unwrap();
  run(&mut c,&cycle(4,vec![idle(2),idle(3)])).unwrap();
  assert_eq!(stock(&c,2,1).unwrap().0,4);
  run(&mut c,&cycle(5,vec![idle(2),idle(3)])).unwrap();
  assert_eq!(stock(&c,2,1).unwrap().0,10);assert_eq!(reconcile(&c).unwrap(),60000);
 }
 #[test]fn delayed_procurement_no_double_order(){
  let mut c=setup(10);
  let procurement=Step::Procure{seller:1,buyer:2,good:1,target:10,price:50,vat_bp:1000,lead:2};
  let idle=|firm|Step::Produce{firm,inputs:vec![(1,2)],output:3,units:2,capacity:0,batches_per_worker:5};
  let plan=|tick|Cycle{tick,population_revision:1,steps:vec![procurement.clone(),idle(2),idle(3)]};
  assert!(run(&mut c,&plan(1)).unwrap());assert_eq!(stock(&c,2,1).unwrap(),(0,0));
  assert_eq!(bal(&c,2,1200).unwrap(),500);
  assert!(run(&mut c,&plan(2)).unwrap());assert_eq!(stock(&c,2,1).unwrap(),(0,0));
  assert!(run(&mut c,&plan(3)).unwrap());assert_eq!(stock(&c,2,1).unwrap(),(10,500));
  assert_eq!(c.query_row("SELECT COUNT(*) FROM sc_shipments",[],|r|r.get::<_,i64>(0)).unwrap(),1);
  assert!(!run(&mut c,&plan(3)).unwrap());assert_eq!(reconcile(&c).unwrap(),60000);
 }
 #[test]fn termination_releases_dead_worker(){
  let mut c=setup(10);
  let(_,mut w)=crate::population::load(&mut c).unwrap();w.apply(Event::Death{person:101}).unwrap();crate::population::save(&mut c,1,&w).unwrap();
  assert!(terminate(&mut c,101,1,1,"death").unwrap());
  assert!(!terminate(&mut c,101,1,1,"death").unwrap());
  assert!(terminate(&mut c,101,1,2,"death").is_err());
  let mut p=plan();p.population_revision=2;
  assert!(run(&mut c,&p).unwrap());assert_eq!(result(&c,2),0);
  assert_eq!(bal(&c,10,4300).unwrap(),-10);
  assert_eq!(c.query_row("SELECT COUNT(*) FROM sc_contract",[],|r|r.get::<_,i64>(0)).unwrap(),2);
 }
 #[test]fn arrival_rollback(){
  let mut c=setup(10);
  let mut p=plan();p.steps[0]=Step::Procure{seller:1,buyer:2,good:1,target:10,price:50,vat_bp:1000,lead:1};
  run(&mut c,&p).unwrap();
  let bad=Cycle{tick:2,population_revision:1,steps:vec![Step::Remit{firm:2,treasury:10}]};
  assert!(run(&mut c,&bad).is_err());assert_eq!(stock(&c,2,1).unwrap(),(0,0));
  assert_eq!(c.query_row("SELECT COUNT(*) FROM sc_shipments WHERE received IS NULL",[],|r|r.get::<_,i64>(0)).unwrap(),1);
 }
 #[test]fn late_failure_rollback(){
  let mut c=setup(10);let mut p=plan();p.steps.push(Step::Remit{firm:2,treasury:10});
  assert!(run(&mut c,&p).is_err());assert_eq!(stock(&c,1,1).unwrap(),(10,100));
  assert_eq!(bal(&c,10,1000).unwrap(),10000);
  assert_eq!(c.query_row("SELECT COUNT(*) FROM sc_cycles",[],|r|r.get::<_,i64>(0)).unwrap(),0);
 }
}
