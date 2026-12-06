use super::MAX_ROWS;
use institution_engine::*;
use std::io::{Cursor,Read};
pub(super) fn put32(b:&mut Vec<u8>,v:u32){b.extend(v.to_le_bytes());}
pub(super) fn put64(b:&mut Vec<u8>,v:u64){b.extend(v.to_le_bytes());}
pub(super) fn byte(c:&mut Cursor<&[u8]>)->Result<u8,String>{let mut a=[0];c.read_exact(&mut a).map_err(|_|"truncated")?;Ok(a[0])}
pub(super) fn u32read(c:&mut Cursor<&[u8]>)->Result<u32,String>{let mut a=[0;4];c.read_exact(&mut a).map_err(|_|"truncated")?;Ok(u32::from_le_bytes(a))}
pub(super) fn u64read(c:&mut Cursor<&[u8]>)->Result<u64,String>{let mut a=[0;8];c.read_exact(&mut a).map_err(|_|"truncated")?;Ok(u64::from_le_bytes(a))}
pub(super) fn count(c:&mut Cursor<&[u8]>)->Result<u32,String>{let n=u32read(c)?;if n>MAX_ROWS{Err("row limit".into())}else{Ok(n)}}
pub(super) fn encode_command(b:&mut Vec<u8>,c:&Command){
    match c {
        Command::Propose{bill,amount}=>{b.push(1);put32(b,*bill);put64(b,*amount);}
        Command::Vote{bill,yes}=>{b.push(2);put32(b,*bill);b.push(u8::from(*yes));}
        Command::Enact{bill}=>{b.push(3);put32(b,*bill);}
        Command::Transfer{bill,amount}=>{b.push(4);put32(b,*bill);put64(b,*amount);}
        Command::Appoint{person}=>{b.push(5);put32(b,person.0);}
    }
}
pub(super) fn decode_command(c:&mut Cursor<&[u8]>)->Result<Command,String>{
    Ok(match byte(c)?{
        1=>Command::Propose{bill:u32read(c)?,amount:u64read(c)?},
        2=>Command::Vote{bill:u32read(c)?,yes:match byte(c)?{0=>false,1=>true,_=>return Err("boolean".into())}},
        3=>Command::Enact{bill:u32read(c)?},
        4=>Command::Transfer{bill:u32read(c)?,amount:u64read(c)?},
        5=>Command::Appoint{person:Person(u32read(c)?)},
        _=>return Err("unknown command".into())
    })
}
pub(super) fn request_bytes(b:&mut Vec<u8>,r:&Request){
    put64(b,r.id);put64(b,r.version);put32(b,r.actor.0);encode_command(b,&r.command);
}
pub(super) fn read_request(c:&mut Cursor<&[u8]>)->Result<Request,String>{
    Ok(Request{id:u64read(c)?,version:u64read(c)?,actor:Person(u32read(c)?),command:decode_command(c)?})
}
pub(super) fn reject_code(r:Reject)->u8{
    match r {Reject::UnknownActor=>1,Reject::Forbidden=>2,Reject::Stale=>3,Reject::Conflict=>4,
        Reject::DuplicateBill=>5,Reject::UnknownBill=>6,Reject::Closed=>7,Reject::DuplicateVote=>8,
        Reject::NoMajority=>9,Reject::AlreadyAppointed=>10,Reject::InvalidAmount=>11,
        Reject::InsufficientFunds=>12,Reject::Ceiling=>13,Reject::Overflow=>14}
}
pub(super) fn world_bytes(e:&Engine)->Vec<u8>{
    let w=e.world();let mut b=Vec::new();
    put64(&mut b,w.version);put64(&mut b,w.treasury);put64(&mut b,w.service);
    put32(&mut b,w.roles.len() as u32);
    for(p,r)in &w.roles{put32(&mut b,p.0);b.push(match r{Role::Executive=>1,Role::Treasurer=>2,Role::Legislator=>3});}
    put32(&mut b,w.bills.len() as u32);
    for(id,v)in &w.bills{
        put32(&mut b,*id);put64(&mut b,v.amount);put64(&mut b,v.spent);b.push(u8::from(v.enacted));
        put32(&mut b,v.votes.len() as u32);
        for(p,y)in &v.votes{put32(&mut b,p.0);b.push(u8::from(*y));}
    }
    put32(&mut b,e.receipts().len() as u32);
    for(id,(r,out))in e.receipts(){
        put64(&mut b,*id);request_bytes(&mut b,r);
        match out{Receipt::Accepted(v)=>{b.push(0);put64(&mut b,*v);},Receipt::Rejected(x)=>b.push(reject_code(*x))}
    }
    b
}
