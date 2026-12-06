//! Versioned, deterministic projection of authoritative institutional receipts.
//! No external delivery guarantee; consumers may replay the immutable projection.
use institution_engine::{Command,Engine,Person,Receipt,Reject,Request};
use std::collections::BTreeSet;

#[derive(Clone,Debug,PartialEq,Eq)]
pub enum DomainEvent {
    BillProposed{bill:u32,amount:u64},
    VoteRecorded{bill:u32,yes:bool},
    LawEnacted{bill:u32},
    BudgetTransferred{bill:u32,amount:u64},
    OfficialAppointed{person:Person},
    CommandRejected{reason:Reject},
}
#[derive(Clone,Debug,PartialEq,Eq)]
pub struct Envelope {
    pub sequence:u64,
    pub command_id:u64,
    pub actor:Person,
    pub world_version:u64,
    pub event:DomainEvent,
}
pub fn project(journal:&[Request],engine:&Engine)->Result<Vec<Envelope>, &'static str>{
    if journal.len()!=engine.receipts().len(){return Err("receipt cardinality")}
    let mut ids=BTreeSet::new();
    let mut version=0u64;
    let mut result=Vec::with_capacity(journal.len());
    for r in journal{
        if !ids.insert(r.id){return Err("duplicate command")}
        let (original,receipt)=engine.receipts().get(&r.id).ok_or("missing receipt")?;
        if original!=r{return Err("request mismatch")}
        let event=match receipt{
            Receipt::Accepted(v)=>{
                if r.version!=version||version.checked_add(1)!=Some(*v){return Err("accepted version")}
                version=*v;
                match r.command{
                    Command::Propose{bill,amount}=>DomainEvent::BillProposed{bill,amount},
                    Command::Vote{bill,yes}=>DomainEvent::VoteRecorded{bill,yes},
                    Command::Enact{bill}=>DomainEvent::LawEnacted{bill},
                    Command::Transfer{bill,amount}=>DomainEvent::BudgetTransferred{bill,amount},
                    Command::Appoint{person}=>DomainEvent::OfficialAppointed{person},
                }
            },
            Receipt::Rejected(reason)=>DomainEvent::CommandRejected{reason:*reason}
        };
        result.push(Envelope{sequence:result.len() as u64+1,command_id:r.id,actor:r.actor,world_version:version,event});
    }
    if version!=engine.world().version{return Err("world version")}
    Ok(result)
}
fn reason_code(r:Reject)->u8{
    match r{Reject::UnknownActor=>1,Reject::Forbidden=>2,Reject::Stale=>3,Reject::Conflict=>4,
        Reject::DuplicateBill=>5,Reject::UnknownBill=>6,Reject::Closed=>7,Reject::DuplicateVote=>8,
        Reject::NoMajority=>9,Reject::AlreadyAppointed=>10,Reject::InvalidAmount=>11,
        Reject::InsufficientFunds=>12,Reject::Ceiling=>13,Reject::Overflow=>14}
}
pub fn canonical(events:&[Envelope])->Vec<u8>{
    let mut b=b"SCE00001".to_vec();
    b.extend((events.len() as u64).to_le_bytes());
    for e in events{
        b.extend(e.sequence.to_le_bytes());b.extend(e.command_id.to_le_bytes());
        b.extend(e.actor.0.to_le_bytes());b.extend(e.world_version.to_le_bytes());
        match e.event{
            DomainEvent::BillProposed{bill,amount}=>{b.push(1);b.extend(bill.to_le_bytes());b.extend(amount.to_le_bytes());},
            DomainEvent::VoteRecorded{bill,yes}=>{b.push(2);b.extend(bill.to_le_bytes());b.push(u8::from(yes));},
            DomainEvent::LawEnacted{bill}=>{b.push(3);b.extend(bill.to_le_bytes());},
            DomainEvent::BudgetTransferred{bill,amount}=>{b.push(4);b.extend(bill.to_le_bytes());b.extend(amount.to_le_bytes());},
            DomainEvent::OfficialAppointed{person}=>{b.push(5);b.extend(person.0.to_le_bytes());},
            DomainEvent::CommandRejected{reason}=>{b.push(6);b.push(reason_code(reason));}
        }
    }
    b
}
#[cfg(test)]
mod tests{
    use super::*;
    #[test] fn projection_all_variants_and_replay(){
        let mut e=Engine::new();let mut j=Vec::new();
        for (actor,command) in [(3,Command::Propose{bill:1,amount:10}),(3,Command::Vote{bill:1,yes:true}),(4,Command::Vote{bill:1,yes:true}),(1,Command::Enact{bill:1}),(1,Command::Appoint{person:Person(6)}),(6,Command::Transfer{bill:1,amount:10}),(6,Command::Transfer{bill:1,amount:1})]{
            let r=Request{id:j.len() as u64+1,version:e.world().version,actor:Person(actor),command};
            let receipt=e.submit(r.clone());assert_eq!(e.submit(r.clone()),receipt);j.push(r);
        }
        let events=project(&j,&e).unwrap();
        assert_eq!(events.iter().map(|x|x.world_version).collect::<Vec<_>>(),vec![1,2,3,4,5,6,6]);
        assert_eq!(events.iter().map(|x|x.event.clone()).collect::<Vec<_>>(),vec![
            DomainEvent::BillProposed{bill:1,amount:10},DomainEvent::VoteRecorded{bill:1,yes:true},DomainEvent::VoteRecorded{bill:1,yes:true},
            DomainEvent::LawEnacted{bill:1},DomainEvent::OfficialAppointed{person:Person(6)},DomainEvent::BudgetTransferred{bill:1,amount:10},DomainEvent::CommandRejected{reason:Reject::Ceiling}]);
        let mut replay=Engine::new();for r in &j{replay.submit(r.clone());}
        assert_eq!(canonical(&events),canonical(&project(&j,&replay).unwrap()));
        assert!(project(&j[..6],&e).is_err());
        let mut wrong=j.clone();wrong[0].actor=Person(999);assert!(project(&wrong,&e).is_err());
        let mut duplicate=j.clone();duplicate[1]=duplicate[0].clone();assert!(project(&duplicate,&e).is_err());
    }
}
