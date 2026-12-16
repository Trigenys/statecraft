//! Fictional multi-currency journal, tax and loan reference slice. Not a national tax law.
use beankeeper::prelude::*;
use rusqlite::{Connection,TransactionBehavior,OptionalExtension,params};
use super::R;
#[derive(Clone,Copy,Debug,PartialEq,Eq)]
pub struct Line{pub account:u16,pub debit:bool,pub amount:i64}
#[derive(Clone,Debug,PartialEq,Eq)]
pub struct Book{pub entity:u64,pub currency:String,pub lines:Vec<Line>}
fn kind(code:u16)->R<AccountType>{match code/1000{1=>Ok(AccountType::Asset),2=>Ok(AccountType::Liability),3=>Ok(AccountType::Equity),4=>Ok(AccountType::Revenue),5=>Ok(AccountType::Expense),_=>Err("unknown chart account".into())}}
pub fn init(c:&Connection)->R<()>{
 c.execute_batch("PRAGMA foreign_keys=ON;
 CREATE TABLE IF NOT EXISTS finance_events(id TEXT PRIMARY KEY, payload TEXT NOT NULL);
 CREATE TABLE IF NOT EXISTS finance_lines(event TEXT NOT NULL REFERENCES finance_events(id), book INTEGER NOT NULL, seq INTEGER NOT NULL, entity INTEGER NOT NULL, currency TEXT NOT NULL, account INTEGER NOT NULL, debit INTEGER NOT NULL CHECK(debit IN(0,1)), amount INTEGER NOT NULL CHECK(amount>0), PRIMARY KEY(event,book,seq));")?;Ok(())
}
fn validated(b:&Book)->R<()>{
 if b.entity==0||b.lines.len()<2{return Err("invalid journal".into());}
 let currency=Currency::from_code(&b.currency)?;
 let mut e=JournalEntry::new(NaiveDate::from_ymd_opt(2026,1,1).unwrap(),"fictional owner journal",currency);
 for l in &b.lines{
  if l.amount<=0{return Err("invalid amount".into());}
  let code=l.account.to_string();
  let a=Account::new(AccountCode::new(&code)?,code.clone(),kind(l.account)?);
  e=if l.debit{e.debit(&a,Amount::new(i128::from(l.amount)))?}else{e.credit(&a,Amount::new(i128::from(l.amount)))?};
 }
 let _=e.post()?;Ok(())
}
// Caller must supply authorized events. Every entity/currency book balances independently.
// Exact replay, conflicting reuse rejected; no half-posted multi-book transaction.
pub fn post(c:&mut Connection,id:&str,books:&[Book])->R<bool>{
 let tx=c.transaction_with_behavior(TransactionBehavior::Immediate)?;
 let result=post_in(&tx,id,books)?;
 tx.commit()?;Ok(result)
}
pub(crate) fn post_in(tx:&rusqlite::Transaction<'_>,id:&str,books:&[Book])->R<bool>{
 if id.is_empty()||id.len()>128||books.is_empty(){return Err("invalid event".into());}
 for b in books{validated(b)?;}
 let payload=format!("{books:?}");
 if let Some(old)=tx.query_row("SELECT payload FROM finance_events WHERE id=?1",[id],|r|r.get::<_,String>(0)).optional()?{
  if old!=payload{return Err("idempotency conflict".into());}
  return Ok(false);
 }
 tx.execute("INSERT INTO finance_events VALUES(?1,?2)",params![id,payload])?;
 for (i,b) in books.iter().enumerate(){for (j,l) in b.lines.iter().enumerate(){
  tx.execute("INSERT INTO finance_lines VALUES(?1,?2,?3,?4,?5,?6,?7,?8)",params![id,i as i64,j as i64,i64::try_from(b.entity)?,b.currency,l.account,l.debit,l.amount])?;
 }}
 Ok(true)
}
fn line(account:u16,debit:bool,amount:i64)->Line{Line{account,debit,amount}}
fn book(entity:u64,currency:&str,lines:Vec<Line>)->Book{Book{entity,currency:currency.into(),lines:lines.into_iter().filter(|l|l.amount!=0).collect()}}
fn positive(n:i64)->R<i64>{if n<=0{Err("nonpositive value".into())}else{Ok(n)}}
// Fictional VAT-exclusive sale, explicit rate basis points, half-up rounding.
pub fn sale(entity:u64,currency:&str,net:i64,cost:i64,vat_bp:u16)->R<Book>{
 positive(net)?;if cost<0||vat_bp>10000{return Err("invalid cost/rate".into());}
 let vat=i64::try_from((i128::from(net)*i128::from(vat_bp)+5000)/10000)?;
 let gross=net.checked_add(vat).ok_or("overflow")?;
 Ok(book(entity,currency,vec![line(1000,true,gross),line(4000,false,net),line(2100,false,vat),line(5000,true,cost),line(1200,false,cost)]))
}
pub fn remit_tax(company:u64,treasury:u64,currency:&str,tax:i64)->R<Vec<Book>>{
 positive(tax)?;if company==treasury{return Err("same entity".into());}
 Ok(vec![book(company,currency,vec![line(2100,true,tax),line(1000,false,tax)]),book(treasury,currency,vec![line(1000,true,tax),line(4100,false,tax)])])
}
// Real upstream schedule. Fixed nominal annual interest in 1/10000 percentage points.
pub fn schedule(principal:i64,rate:u32,months:u32)->R<AmortizationSchedule>{
 positive(principal)?;
 Ok(LoanTerms::new(Amount::new(i128::from(principal)),AnnualRate::new(rate)?,LoanTerm::new(months)?)?.schedule()?)
}
pub fn originate(bank:u64,borrower:u64,currency:&str,principal:i64)->R<Vec<Book>>{
 positive(principal)?;if bank==borrower{return Err("same entity".into());}
 Ok(vec![book(bank,currency,vec![line(1300,true,principal),line(1000,false,principal)]),book(borrower,currency,vec![line(1000,true,principal),line(2200,false,principal)])])
}
pub fn repay(bank:u64,borrower:u64,currency:&str,p:&LoanPayment)->R<Vec<Book>>{
 if bank==borrower{return Err("same entity".into());}
 let principal=i64::try_from(p.principal.minor_units())?;let interest=i64::try_from(p.interest.minor_units())?;
 let amount=positive(i64::try_from(p.payment.minor_units())?)?;
 if principal<0||interest<0||principal.checked_add(interest)!=Some(amount){return Err("invalid installment".into());}
 Ok(vec![book(bank,currency,vec![line(1000,true,amount),line(1300,false,principal),line(4200,false,interest)]),book(borrower,currency,vec![line(2200,true,principal),line(5200,true,interest),line(1000,false,amount)])])
}
// Scenario quote in target minor units per source minor unit, not live FX.
// Dealer counterlegs balance each currency independently; no cross-currency sums.
pub fn exchange(client:u64,dealer:u64,from:&str,to:&str,amount:i64,num:u64,den:u64)->R<Vec<Book>>{
 positive(amount)?;if client==dealer||from==to||num==0||den==0{return Err("invalid FX".into());}
 let target=positive(i64::try_from((u128::try_from(amount)?*u128::from(num)+u128::from(den)/2)/u128::from(den))?)?;
 Ok(vec![book(client,from,vec![line(1400,true,amount),line(1000,false,amount)]),book(dealer,from,vec![line(1000,true,amount),line(2400,false,amount)]),book(client,to,vec![line(1000,true,target),line(2400,false,target)]),book(dealer,to,vec![line(1400,true,target),line(1000,false,target)])])
}
#[cfg(test)]
mod tests{
 use super::*;
 #[test]fn tax_loan_fx_books(){
  let mut c=Connection::open_in_memory().unwrap();init(&c).unwrap();
  let sale=sale(1,"USD",10000,6000,1800).unwrap();
  assert_eq!(sale.lines,vec![line(1000,true,11800),line(4000,false,10000),line(2100,false,1800),line(5000,true,6000),line(1200,false,6000)]);
  assert!(post(&mut c,"sale",&[sale.clone()]).unwrap());assert!(!post(&mut c,"sale",&[sale]).unwrap());
  assert!(post(&mut c,"tax",&remit_tax(1,2,"USD",1800).unwrap()).unwrap());
  let s=schedule(120000,120000,12).unwrap();
  assert_eq!(s.payments.last().unwrap().balance.minor_units(),0);
  assert_eq!(s.payments.iter().map(|p|p.principal.minor_units()).sum::<i128>(),120000);
  assert!(s.total_interest.minor_units()>0);
  post(&mut c,"loan",&originate(3,1,"USD",120000).unwrap()).unwrap();
  for p in &s.payments{post(&mut c,&format!("loan-payment-{}",p.number),&repay(3,1,"USD",p).unwrap()).unwrap();}
  let fx=exchange(1,4,"USD","EUR",10000,9,10).unwrap();assert_eq!(fx[2].lines[0].amount,9000);
  post(&mut c,"fx",&fx).unwrap();
  let invalid:i64=c.query_row("SELECT COUNT(*) FROM (SELECT event,book,SUM(CASE WHEN debit=1 THEN amount ELSE -amount END) AS delta FROM finance_lines GROUP BY event,book HAVING delta!=0)",[],|r|r.get(0)).unwrap();
  assert_eq!(invalid,0);
  let balance:i64=c.query_row("SELECT SUM(CASE WHEN debit=1 THEN amount ELSE -amount END) FROM finance_lines WHERE entity=3 AND account=1300",[],|r|r.get(0)).unwrap();assert_eq!(balance,0);
 }
 #[test]fn rejects_invalid_and_conflicting(){
  let mut c=Connection::open_in_memory().unwrap();init(&c).unwrap();
  let good=sale(1,"USD",100,50,0).unwrap();post(&mut c,"sale",&[good.clone()]).unwrap();
  let bad=book(2,"USD",vec![line(1000,true,100),line(4000,false,99)]);
  assert!(post(&mut c,"new",&[good,bad]).is_err());
  assert!(post(&mut c,"sale",&[sale(1,"USD",101,50,0).unwrap()]).is_err());
  assert_eq!(c.query_row("SELECT COUNT(*) FROM finance_events",[],|r|r.get::<_,i64>(0)).unwrap(),1);
  assert!(schedule(0,0,12).is_err());assert!(exchange(1,2,"USD","EUR",100,1,0).is_err());
 }
}
