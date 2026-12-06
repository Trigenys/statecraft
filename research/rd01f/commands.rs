//! Synthetic institutional command kernel. Not a real constitution or production auth system.
use std::collections::{BTreeMap,BTreeSet};

#[derive(Debug,Clone,Copy,PartialEq,Eq,PartialOrd,Ord)]
struct Person(u32);
#[derive(Debug,Clone,Copy,PartialEq,Eq)]
enum Role { Executive, Treasurer, Legislator }
#[derive(Debug,Clone,PartialEq,Eq)]
enum Command {
    Propose { bill:u32, amount:u64 },
    Vote { bill:u32, yes:bool },
    Enact { bill:u32 },
    Transfer { bill:u32, amount:u64 },
    Appoint { person:Person },
}
#[derive(Debug,Clone,PartialEq,Eq)]
struct Request { id:u64, version:u64, actor:Person, command:Command }
#[derive(Debug,Clone,Copy,PartialEq,Eq)]
enum Reject { UnknownActor, Forbidden, Stale, Conflict, DuplicateBill, UnknownBill, Closed, DuplicateVote, NoMajority, AlreadyAppointed, InvalidAmount, InsufficientFunds, Ceiling, Overflow }
#[derive(Debug,Clone,Copy,PartialEq,Eq)]
enum Receipt { Accepted(u64), Rejected(Reject) }
#[derive(Debug,Clone,PartialEq,Eq)]
struct Bill { amount:u64, votes:BTreeMap<Person,bool>, enacted:bool, spent:u64 }
#[derive(Debug,Clone,PartialEq,Eq)]
struct World {
    version:u64, roles:BTreeMap<Person,Role>, treasury:u64, service:u64,
    bills:BTreeMap<u32,Bill>,
}
#[derive(Debug,Clone,PartialEq,Eq)]
struct Engine { world:World, receipts:BTreeMap<u64,(Request,Receipt)> }
impl Engine {
    fn new() -> Self {
        Self { world:World { version:0, roles:BTreeMap::from([(Person(1),Role::Executive),(Person(2),Role::Treasurer),(Person(3),Role::Legislator),(Person(4),Role::Legislator),(Person(5),Role::Legislator)]),
            treasury:10_000,service:0,bills:BTreeMap::new() }, receipts:BTreeMap::new() }
    }
    fn submit(&mut self, r:Request)->Receipt {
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
    fn invariant(&self) {
        assert_eq!(self.treasury+self.service,10_000);
        assert!(self.bills.values().all(|b|b.spent<=b.amount && (b.enacted || b.spent==0)));
        assert_eq!(self.bills.values().map(|b|b.spent).sum::<u64>(),self.service);
    }
}
fn request(e:&Engine,id:u64,actor:u32,command:Command)->Request {
    Request{id,version:e.world.version,actor:Person(actor),command}
}
fn step(e:&mut Engine,log:&mut Vec<Request>,actor:u32,command:Command,expected:Option<Reject>) {
    let r=request(e,log.len() as u64+1,actor,command);
    let before=e.world.clone(); let out=e.submit(r.clone());
    if let Some(err)=expected {
        assert_eq!(out,Receipt::Rejected(err));assert_eq!(e.world,before);
    } else {assert_eq!(out,Receipt::Accepted(before.version+1));}
    let saved=e.clone();
    assert_eq!(e.submit(r.clone()),out); assert_eq!(*e,saved);
    let mut collision=r.clone();collision.actor=Person(999);
    assert_eq!(e.submit(collision),Receipt::Rejected(Reject::Conflict)); assert_eq!(*e,saved);
    e.world.invariant();log.push(r);
}
fn scenario(seed:u32)->(Engine,usize) {
    use Command::*;use Reject::*;
    let mut e=Engine::new();let mut log=Vec::new();
    step(&mut e,&mut log,999,Propose{bill:1,amount:9000},Some(UnknownActor));
    step(&mut e,&mut log,2,Propose{bill:1,amount:9000},Some(Forbidden));
    step(&mut e,&mut log,3,Propose{bill:1,amount:0},Some(InvalidAmount));
    step(&mut e,&mut log,3,Propose{bill:1,amount:9000},None);
    step(&mut e,&mut log,4,Propose{bill:1,amount:1},Some(DuplicateBill));
    step(&mut e,&mut log,3,Vote{bill:2,yes:true},Some(UnknownBill));
    step(&mut e,&mut log,2,Transfer{bill:1,amount:1},Some(Closed));
    step(&mut e,&mut log,3,Vote{bill:1,yes:true},None);
    step(&mut e,&mut log,3,Vote{bill:1,yes:false},Some(DuplicateVote));
    step(&mut e,&mut log,1,Enact{bill:1},Some(NoMajority));
    step(&mut e,&mut log,4,Vote{bill:1,yes:true},None);
    step(&mut e,&mut log,5,Enact{bill:1},Some(Forbidden));
    step(&mut e,&mut log,1,Enact{bill:1},None);
    step(&mut e,&mut log,5,Vote{bill:1,yes:false},Some(Closed));
    step(&mut e,&mut log,1,Appoint{person:Person(6)},None);
    step(&mut e,&mut log,1,Appoint{person:Person(6)},Some(AlreadyAppointed));
    step(&mut e,&mut log,6,Transfer{bill:1,amount:9001},Some(Ceiling));
    // Generated spending workload; separate arithmetic oracle.
    let mut rng=seed;let mut spent=0u64;
    for _ in 0..100 {
        rng=rng.wrapping_mul(1664525).wrapping_add(1013904223);
        let amount=u64::from(rng%400+1);
        let reject=if spent+amount>9000 {Some(Ceiling)} else {spent+=amount;None};
        step(&mut e,&mut log,2,Transfer{bill:1,amount},reject);
        assert_eq!(e.world.service,spent);
    }
    step(&mut e,&mut log,3,Propose{bill:2,amount:20_000},None);
    step(&mut e,&mut log,3,Vote{bill:2,yes:true},None);
    step(&mut e,&mut log,4,Vote{bill:2,yes:true},None);
    step(&mut e,&mut log,1,Enact{bill:2},None);
    step(&mut e,&mut log,2,Transfer{bill:2,amount:10_001},Some(InsufficientFunds));
    let mut stale=request(&e,log.len() as u64+1,2,Transfer{bill:2,amount:1}); stale.version-=1;
    let before=e.world.clone();assert_eq!(e.submit(stale.clone()),Receipt::Rejected(Stale));assert_eq!(e.world,before);log.push(stale);
    step(&mut e,&mut log,2,Transfer{bill:2,amount:1},None);
    // Reconstruct from actual command inputs, including refusals.
    let mut replay=Engine::new();for r in &log {replay.submit(r.clone());}assert_eq!(replay,e);
    // Checkpoint model: logical in-memory clone; not a durable serialization test.
    let mut checkpoint=Engine::new();for r in &log[..50] {checkpoint.submit(r.clone());}
    let mut restored=checkpoint.clone();for r in &log[50..] {restored.submit(r.clone());}assert_eq!(restored,e);
    (e,log.len())
}
fn main(){
    let(mut total,mut accepted,mut rejected)=(0usize,0u64,0usize);
    for seed in 1..=100 {
        let(e,n)=scenario(seed);
        total+=n;accepted+=e.world.version;rejected+=n-e.world.version as usize;
        println!("CASE\t{}\t{}\t{}\t{}\t{}",seed,n,e.world.version,e.world.treasury,e.world.service);
    }
    assert_eq!(total,accepted as usize+rejected);
    // Explicit overflow path must reject atomically.
    let mut e=Engine::new(); e.world.version=u64::MAX;let before=e.world.clone();
    let r=request(&e,1,3,Command::Propose{bill:1,amount:1});
    assert_eq!(e.submit(r),Receipt::Rejected(Reject::Overflow));assert_eq!(e.world,before);
    // Every eligible legislator has a stable typed identity.
    assert_eq!(e.world.roles.keys().copied().collect::<BTreeSet<_>>().len(),5);
    println!("RD01F_PASS\t100\t{}\t{}\t{}",total,accepted,rejected);
}
