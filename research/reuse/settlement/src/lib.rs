//! Isolated owner-side cash/stock settlement candidate, single good/currency.
use beankeeper::prelude::*;
use rusqlite::{Connection,TransactionBehavior,OptionalExtension,params};
use statecraft_reuse_qualification::market::{self,Buy,Sell,PriceRule};
use std::collections::BTreeSet;
pub mod population;
pub mod finance;
pub mod production;
pub mod supply;
pub mod projects;
type R<T>=Result<T,Box<dyn std::error::Error>>;
pub fn init(c:&Connection)->R<()>{
    c.execute_batch("PRAGMA foreign_keys=ON;
    CREATE TABLE IF NOT EXISTS wallets(id INTEGER PRIMARY KEY CHECK(id>0), cash INTEGER NOT NULL CHECK(cash>=0), stock INTEGER NOT NULL CHECK(stock>=0));
    CREATE TABLE IF NOT EXISTS receipts(id TEXT PRIMARY KEY, request TEXT NOT NULL, price INTEGER NOT NULL, quantity INTEGER NOT NULL);
    CREATE TABLE IF NOT EXISTS postings(receipt TEXT NOT NULL REFERENCES receipts(id), wallet INTEGER NOT NULL REFERENCES wallets(id), cash_delta INTEGER NOT NULL, stock_delta INTEGER NOT NULL, PRIMARY KEY(receipt,wallet));")?;Ok(())
}
#[derive(Clone,Copy,Debug,PartialEq,Eq)]
pub struct Order{pub wallet:i64,pub limit:u64}
#[derive(Clone,Copy,Debug,PartialEq,Eq)]
pub struct Receipt{pub price:u64,pub quantity:u64,pub replay:bool}
pub fn settle(c:&mut Connection,id:&str,current:u64,rule:PriceRule,buys:&[Order],sells:&[Order])->R<Receipt>{
    if id.is_empty()||id.len()>128{return Err("invalid receipt ID".into());}
    let mut b=buys.to_vec();let mut s=sells.to_vec();
    b.sort_by_key(|x|x.wallet);s.sort_by_key(|x|x.wallet);
    let mut ids=BTreeSet::new();
    if b.iter().chain(&s).any(|o|o.wallet<=0||o.wallet>999999||!ids.insert(o.wallet)){return Err("duplicate or invalid wallet".into());}
    let request=format!("{current}:{}:{}:{}:{b:?}:{s:?}",rule.floor,rule.ceiling,rule.step);
    let tx=c.transaction_with_behavior(TransactionBehavior::Immediate)?;
    if let Some((old,price,quantity))=tx.query_row("SELECT request,price,quantity FROM receipts WHERE id=?1",[id],|r|Ok((r.get::<_,String>(0)?,r.get::<_,u64>(1)?,r.get::<_,u64>(2)?))).optional()?{
        if old!=request{return Err("idempotency conflict".into());}
        tx.commit()?;return Ok(Receipt{price,quantity,replay:true});
    }
    let balance=|wallet:i64|->R<(u64,u64)>{Ok(tx.query_row("SELECT cash,stock FROM wallets WHERE id=?1",[wallet],|r|Ok((r.get(0)?,r.get(1)?)))?)};
    let mut bb=Vec::new();let mut ss=Vec::new();
    for x in b{let(cash,_)=balance(x.wallet)?;bb.push(Buy{id:x.wallet as u64,demand:x.limit,budget:cash});}
    for x in s{let(_,stock)=balance(x.wallet)?;ss.push(Sell{id:x.wallet as u64,supply:x.limit.min(stock)});}
    let proposal=market::clear(current,rule,&bb,&ss)?;
    let price=i64::try_from(proposal.price)?;let quantity=i64::try_from(proposal.quantity)?;
    let mut entry=JournalEntry::new(NaiveDate::from_ymd_opt(2026,1,1).unwrap(),"fictional market clearing",Currency::USD);
    let mut changes=Vec::new();
    for (buyer,fills) in [(true,&proposal.buyers),(false,&proposal.sellers)]{
        for f in fills{
            if f.quantity==0{continue;}
            let amount=i64::try_from(f.money)?;let q=i64::try_from(f.quantity)?;
            let code=format!("{:06}",f.id);
            let account=Account::new(AccountCode::new(&code)?,code.clone(),AccountType::Asset);
            // Cash is an asset: debit seller, credit buyer. Separate full entity
            // inventory/revenue/expense books are outside this cash-transfer slice.
            entry=if buyer{entry.credit(&account,Amount::new(i128::from(amount)))?}else{entry.debit(&account,Amount::new(i128::from(amount)))?};
            changes.push((f.id as i64,if buyer{-amount}else{amount},if buyer{q}else{-q}));
        }
    }
    if proposal.quantity>0{let _validated=entry.post()?;}
    tx.execute("INSERT INTO receipts VALUES(?1,?2,?3,?4)",params![id,request,price,quantity])?;
    for (wallet,dc,ds) in changes{
        let(cash,stock)=balance(wallet)?;
        let cash=i64::try_from(i128::from(cash)+i128::from(dc))?;
        let stock=i64::try_from(i128::from(stock)+i128::from(ds))?;
        if cash<0||stock<0{return Err("insufficient balance".into());}
        tx.execute("UPDATE wallets SET cash=?1,stock=?2 WHERE id=?3",params![cash,stock,wallet])?;
        tx.execute("INSERT INTO postings VALUES(?1,?2,?3,?4)",params![id,wallet,dc,ds])?;
    }
    tx.commit()?;Ok(Receipt{price:proposal.price,quantity:proposal.quantity,replay:false})
}
#[cfg(test)]
mod tests{
    use super::*;
    const RULE:PriceRule=PriceRule{floor:50,ceiling:150,step:10};
    #[test]fn atomic_reopen_replay(){
        let path=std::env::temp_dir().join(format!("statecraft-settlement-{}-{}.sqlite",std::process::id(),std::time::SystemTime::now().duration_since(std::time::UNIX_EPOCH).unwrap().as_nanos()));
        let b=[Order{wallet:1,limit:120}];let s=[Order{wallet:2,limit:90}];
        {let mut c=Connection::open(&path).unwrap();init(&c).unwrap();
        c.execute_batch("INSERT INTO wallets VALUES(1,13200,0),(2,0,90);").unwrap();
        assert_eq!(settle(&mut c,"trade-1",100,RULE,&b,&s).unwrap(),Receipt{price:110,quantity:90,replay:false});}
        {let mut c=Connection::open(&path).unwrap();init(&c).unwrap();
        assert!(settle(&mut c,"trade-1",100,RULE,&b,&s).unwrap().replay);
        assert!(settle(&mut c,"trade-1",100,RULE,&[Order{wallet:1,limit:119}],&s).is_err());
        let w:(i64,i64)=c.query_row("SELECT cash,stock FROM wallets WHERE id=1",[],|r|Ok((r.get(0)?,r.get(1)?))).unwrap();
        assert_eq!(w,(3300,90));
        let totals:(i64,i64)=c.query_row("SELECT SUM(cash),SUM(stock) FROM wallets",[],|r|Ok((r.get(0)?,r.get(1)?))).unwrap();
        assert_eq!(totals,(13200,90));
        let journal:(i64,i64,i64)=c.query_row("SELECT COUNT(*),SUM(cash_delta),SUM(stock_delta) FROM postings",[],|r|Ok((r.get(0)?,r.get(1)?,r.get(2)?))).unwrap();
        assert_eq!(journal,(2,0,0));}
        std::fs::remove_file(path).unwrap();
    }
    #[test]fn rollback_on_overflow(){
        let mut c=Connection::open_in_memory().unwrap();init(&c).unwrap();
        c.execute_batch("INSERT INTO wallets VALUES(1,1000,0),(2,9223372036854775807,1);").unwrap();
        assert!(settle(&mut c,"overflow",100,RULE,&[Order{wallet:1,limit:1}],&[Order{wallet:2,limit:1}]).is_err());
        assert_eq!(c.query_row("SELECT COUNT(*) FROM receipts",[],|r|r.get::<_,i64>(0)).unwrap(),0);
        assert_eq!(c.query_row("SELECT cash FROM wallets WHERE id=1",[],|r|r.get::<_,i64>(0)).unwrap(),1000);
    }
    #[test]fn upstream_rejects_unbalanced(){
        let a=Account::new(AccountCode::new("1000").unwrap(),"cash",AccountType::Asset);
        let b=Account::new(AccountCode::new("2000").unwrap(),"cash",AccountType::Asset);
        assert!(JournalEntry::new(NaiveDate::from_ymd_opt(2026,1,1).unwrap(),"invalid",Currency::USD).debit(&a,Amount::new(100)).unwrap().credit(&b,Amount::new(99)).unwrap().post().is_err());
    }
}
