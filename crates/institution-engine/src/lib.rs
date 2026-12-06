//! Synthetic institutional command kernel. Not a real constitution or production auth system.
use std::collections::BTreeMap;

#[derive(Debug,Clone,Copy,PartialEq,Eq,PartialOrd,Ord)]
pub struct Person(pub u32);
#[derive(Debug,Clone,Copy,PartialEq,Eq)]
pub enum Role { Executive, Treasurer, Legislator }
#[derive(Debug,Clone,PartialEq,Eq)]
pub enum Command {
    Propose { bill:u32, amount:u64 },
    Vote { bill:u32, yes:bool },
    Enact { bill:u32 },
    Transfer { bill:u32, amount:u64 },
    Appoint { person:Person },
}
#[derive(Debug,Clone,PartialEq,Eq)]
pub struct Request { pub id:u64, pub version:u64, pub actor:Person, pub command:Command }
#[derive(Debug,Clone,Copy,PartialEq,Eq)]
pub enum Reject { UnknownActor, Forbidden, Stale, Conflict, DuplicateBill, UnknownBill, Closed, DuplicateVote, NoMajority, AlreadyAppointed, InvalidAmount, InsufficientFunds, Ceiling, Overflow }
#[derive(Debug,Clone,Copy,PartialEq,Eq)]
pub enum Receipt { Accepted(u64), Rejected(Reject) }
#[derive(Debug,Clone,PartialEq,Eq)]
pub struct Bill { pub amount:u64, pub votes:BTreeMap<Person,bool>, pub enacted:bool, pub spent:u64 }
#[derive(Debug,Clone,PartialEq,Eq)]
pub struct World {
    pub version:u64, pub roles:BTreeMap<Person,Role>, pub treasury:u64, pub service:u64,
    pub bills:BTreeMap<u32,Bill>,
}
#[derive(Debug,Clone,PartialEq,Eq)]
pub struct Engine { world:World, receipts:BTreeMap<u64,(Request,Receipt)> }
impl Engine {
    pub fn world(&self)->&World { &self.world }
    pub fn receipts(&self)->&BTreeMap<u64,(Request,Receipt)> { &self.receipts }
    pub fn new() -> Self {
        Self { world:World { version:0, roles:BTreeMap::from([(Person(1),Role::Executive),(Person(2),Role::Treasurer),(Person(3),Role::Legislator),(Person(4),Role::Legislator),(Person(5),Role::Legislator)]),
            treasury:10_000,service:0,bills:BTreeMap::new() }, receipts:BTreeMap::new() }
    }
    pub fn submit(&mut self, r:Request)->Receipt {
        if let Some((old,outcome))=self.receipts.get(&r.id) {
            return if old==&r {*outcome} else {Receipt::Rejected(Reject::Conflict)};
        }
        // Copy-on-write for the lab only; production may use a validated mutation plan.
        let mut candidate=self.world.clone();
        let outcome=match candidate.apply(&r) {
            Ok(())=>{self.world=candidate;Receipt::Accepted(self.world.version)},
            Err(e)=>Receipt::Rejected(e),
        };
        self.receipts.insert(r.id,(r,outcome));
        outcome
    }
}
impl World {
    fn apply(&mut self,r:&Request)->Result<(),Reject> {
        if r.version!=self.version {return Err(Reject::Stale)}
        let role=*self.roles.get(&r.actor).ok_or(Reject::UnknownActor)?;
        let next=self.version.checked_add(1).ok_or(Reject::Overflow)?;
        match r.command {
            Command::Propose{bill,amount}=>{
                if role!=Role::Legislator {return Err(Reject::Forbidden)}
                if amount==0 {return Err(Reject::InvalidAmount)}
                if self.bills.contains_key(&bill) {return Err(Reject::DuplicateBill)}
                self.bills.insert(bill,Bill{amount,votes:BTreeMap::new(),enacted:false,spent:0});
            }
            Command::Vote{bill,yes}=>{
                if role!=Role::Legislator {return Err(Reject::Forbidden)}
                let b=self.bills.get_mut(&bill).ok_or(Reject::UnknownBill)?;
                if b.enacted {return Err(Reject::Closed)}
                if b.votes.contains_key(&r.actor) {return Err(Reject::DuplicateVote)}
                b.votes.insert(r.actor,yes);
            }
            Command::Enact{bill}=>{
                if role!=Role::Executive {return Err(Reject::Forbidden)}
                let eligible=self.roles.values().filter(|v|**v==Role::Legislator).count();
                let b=self.bills.get_mut(&bill).ok_or(Reject::UnknownBill)?;
                if b.enacted {return Err(Reject::Closed)}
                if b.votes.values().filter(|v|**v).count()<=eligible/2 {return Err(Reject::NoMajority)}
                b.enacted=true;
            }
            Command::Transfer{bill,amount}=>{
                if role!=Role::Treasurer {return Err(Reject::Forbidden)}
                if amount==0 {return Err(Reject::InvalidAmount)}
                let b=self.bills.get_mut(&bill).ok_or(Reject::UnknownBill)?;
                if !b.enacted {return Err(Reject::Closed)}
                let spent=b.spent.checked_add(amount).ok_or(Reject::Overflow)?;
                if spent>b.amount {return Err(Reject::Ceiling)}
                let treasury=self.treasury.checked_sub(amount).ok_or(Reject::InsufficientFunds)?;
                let service=self.service.checked_add(amount).ok_or(Reject::Overflow)?;
                b.spent=spent;self.treasury=treasury;self.service=service;
            }
            Command::Appoint{person}=>{
                if role!=Role::Executive {return Err(Reject::Forbidden)}
                if self.roles.contains_key(&person) {return Err(Reject::AlreadyAppointed)}
                self.roles.insert(person,Role::Treasurer);
            }
        }
        self.version=next; Ok(())
    }
    pub fn invariant(&self) {
        assert_eq!(self.treasury+self.service,10_000);
        assert!(self.bills.values().all(|b|b.spent<=b.amount && (b.enacted || b.spent==0)));
        assert_eq!(self.bills.values().map(|b|b.spent).sum::<u64>(),self.service);
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn rejected_and_duplicate_requests_are_atomic() {
        let mut e=Engine::new();
        let r=Request{id:1,version:0,actor:Person(2),command:Command::Propose{bill:1,amount:10}};
        let initial=e.world().clone();
        assert_eq!(e.submit(r.clone()),Receipt::Rejected(Reject::Forbidden));
        assert_eq!(e.world(),&initial);
        let saved=e.clone();
        assert_eq!(e.submit(r.clone()),Receipt::Rejected(Reject::Forbidden));
        assert_eq!(e,saved);
        let mut different=r;different.version=1;
        assert_eq!(e.submit(different),Receipt::Rejected(Reject::Conflict));
        assert_eq!(e,saved);
        e.world().invariant();
    }
}
