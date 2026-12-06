// Appended to the pinned RD-01F fixture by build.py.
use std::cmp::Reverse;
use std::collections::BinaryHeap;
use std::io::{Cursor,Read};

const MAGIC:&[u8;8]=b"SCG00001";
const MAX_ROWS:u32=20000;
#[derive(Clone,Debug,PartialEq,Eq)]
struct Pending { id:u64, due:u32, actor:Person, command:Command }
#[derive(Clone)]
struct Kernel {
    seed:u64,tick:u32,next:u64, engine:Engine,
    pending:BTreeMap<u64,Pending>, heap:BinaryHeap<Reverse<(u32,u64)>>,
    journal:Vec<Request>, cancelled:BTreeSet<u64>,
}
fn put32(b:&mut Vec<u8>,v:u32){b.extend(v.to_le_bytes());}
fn put64(b:&mut Vec<u8>,v:u64){b.extend(v.to_le_bytes());}
fn byte(c:&mut Cursor<&[u8]>)->Result<u8,String>{let mut a=[0];c.read_exact(&mut a).map_err(|_|"truncated")?;Ok(a[0])}
fn u32read(c:&mut Cursor<&[u8]>)->Result<u32,String>{let mut a=[0;4];c.read_exact(&mut a).map_err(|_|"truncated")?;Ok(u32::from_le_bytes(a))}
fn u64read(c:&mut Cursor<&[u8]>)->Result<u64,String>{let mut a=[0;8];c.read_exact(&mut a).map_err(|_|"truncated")?;Ok(u64::from_le_bytes(a))}
fn count(c:&mut Cursor<&[u8]>)->Result<u32,String>{let n=u32read(c)?;if n>MAX_ROWS{Err("row limit".into())}else{Ok(n)}}
fn encode_command(b:&mut Vec<u8>,c:&Command){
    match c {
        Command::Propose{bill,amount}=>{b.push(1);put32(b,*bill);put64(b,*amount);}
        Command::Vote{bill,yes}=>{b.push(2);put32(b,*bill);b.push(u8::from(*yes));}
        Command::Enact{bill}=>{b.push(3);put32(b,*bill);}
        Command::Transfer{bill,amount}=>{b.push(4);put32(b,*bill);put64(b,*amount);}
        Command::Appoint{person}=>{b.push(5);put32(b,person.0);}
    }
}
fn decode_command(c:&mut Cursor<&[u8]>)->Result<Command,String>{
    Ok(match byte(c)?{
        1=>Command::Propose{bill:u32read(c)?,amount:u64read(c)?},
        2=>Command::Vote{bill:u32read(c)?,yes:match byte(c)?{0=>false,1=>true,_=>return Err("boolean".into())}},
        3=>Command::Enact{bill:u32read(c)?},
        4=>Command::Transfer{bill:u32read(c)?,amount:u64read(c)?},
        5=>Command::Appoint{person:Person(u32read(c)?)},
        _=>return Err("unknown command".into())
    })
}
fn request_bytes(b:&mut Vec<u8>,r:&Request){
    put64(b,r.id);put64(b,r.version);put32(b,r.actor.0);encode_command(b,&r.command);
}
fn read_request(c:&mut Cursor<&[u8]>)->Result<Request,String>{
    Ok(Request{id:u64read(c)?,version:u64read(c)?,actor:Person(u32read(c)?),command:decode_command(c)?})
}
fn reject_code(r:Reject)->u8{
    match r {Reject::UnknownActor=>1,Reject::Forbidden=>2,Reject::Stale=>3,Reject::Conflict=>4,
        Reject::DuplicateBill=>5,Reject::UnknownBill=>6,Reject::Closed=>7,Reject::DuplicateVote=>8,
        Reject::NoMajority=>9,Reject::AlreadyAppointed=>10,Reject::InvalidAmount=>11,
        Reject::InsufficientFunds=>12,Reject::Ceiling=>13,Reject::Overflow=>14}
}
fn world_bytes(e:&Engine)->Vec<u8>{
    let w=&e.world;let mut b=Vec::new();
    put64(&mut b,w.version);put64(&mut b,w.treasury);put64(&mut b,w.service);
    put32(&mut b,w.roles.len() as u32);
    for(p,r)in &w.roles{put32(&mut b,p.0);b.push(match r{Role::Executive=>1,Role::Treasurer=>2,Role::Legislator=>3});}
    put32(&mut b,w.bills.len() as u32);
    for(id,v)in &w.bills{
        put32(&mut b,*id);put64(&mut b,v.amount);put64(&mut b,v.spent);b.push(u8::from(v.enacted));
        put32(&mut b,v.votes.len() as u32);
        for(p,y)in &v.votes{put32(&mut b,p.0);b.push(u8::from(*y));}
    }
    put32(&mut b,e.receipts.len() as u32);
    for(id,(r,out))in &e.receipts{
        put64(&mut b,*id);request_bytes(&mut b,r);
        match out{Receipt::Accepted(v)=>{b.push(0);put64(&mut b,*v);},Receipt::Rejected(x)=>b.push(reject_code(*x))}
    }
    b
}
// Domain and attempt are separate counter words; slot is a stable per-tick proposal identity.
fn bounded(seed:u64,tick:u32,slot:u32,domain:u32,n:u32)->u32{
    assert!(n>0);
    let limit=(1u64<<32)-(1u64<<32)%u64::from(n);
    for attempt in 0..1024u32{
        let x=philox([tick,slot,domain,attempt],[seed as u32,(seed>>32) as u32])[0];
        if u64::from(x)<limit{return x%n;}
    }
    panic!("draw attempt cap")
}
impl Kernel{
    fn new(seed:u64)->Self{
        Self{seed,tick:0,next:1,engine:Engine::new(),pending:BTreeMap::new(),heap:BinaryHeap::new(),journal:Vec::new(),cancelled:BTreeSet::new()}
    }
    fn alloc(&mut self)->u64{let id=self.next;self.next=self.next.checked_add(1).unwrap();id}
    fn issue(&mut self,actor:u32,command:Command)->Receipt{
        let id=self.alloc();
        self.execute(id,Person(actor),command)
    }
    fn execute(&mut self,id:u64,actor:Person,command:Command)->Receipt{
        let r=Request{id,version:self.engine.world.version,actor,command};
        let out=self.engine.submit(r.clone());self.journal.push(r);out
    }
    fn schedule(&mut self,due:u32,actor:Person,command:Command)->u64{
        assert!(due>self.tick);let id=self.alloc();
        self.pending.insert(id,Pending{id,due,actor,command});self.heap.push(Reverse((due,id)));id
    }
    fn cancel(&mut self,id:u64){
        if self.pending.remove(&id).is_some(){assert!(self.cancelled.insert(id));}
    }
    fn tick_once(&mut self){
        self.tick+=1;let t=self.tick;
        while let Some(Reverse((due,id)))=self.heap.peek().copied(){
            if due>t{break}self.heap.pop();
            if let Some(p)=self.pending.remove(&id){self.execute(id,p.actor,p.command);}
        }
        // External synthetic proposal generation with fixed coordinate domains.
        for slot in 0..8{
            let due=t+1+bounded(self.seed,t,slot,1,7);
            let actor=match bounded(self.seed,t,slot,2,4){0=>1,1=>6,_=>2};
            let amount=1+u64::from(bounded(self.seed,t,slot,3,200));
            let id=self.schedule(due,Person(actor),Command::Transfer{bill:1,amount});
            if bounded(self.seed,t,slot,4,11)==0{self.cancel(id);}
        }
        self.engine.world.invariant();
    }
    fn bootstrap(&mut self){
        use Command::*;
        for(a,c)in [(3,Propose{bill:1,amount:9000}),(3,Vote{bill:1,yes:true}),(4,Vote{bill:1,yes:true}),(1,Enact{bill:1}),(1,Appoint{person:Person(6)})]{
            assert!(matches!(self.issue(a,c),Receipt::Accepted(_)));
        }
    }
    fn invariant(&self)->bool{
        let mut ids=BTreeSet::new();
        for r in &self.journal{if r.id==0||r.id>=self.next||!ids.insert(r.id){return false}}
        for p in self.pending.values(){if p.due<=self.tick||p.id==0||p.id>=self.next||!ids.insert(p.id){return false}}
        for &id in &self.cancelled{if id==0||id>=self.next||!ids.insert(id){return false}}
        ids.len() as u64==self.next-1 && self.engine.receipts.len()==self.journal.len()
    }
    fn encode(&self)->Vec<u8>{
        let mut b=MAGIC.to_vec();put64(&mut b,self.seed);put32(&mut b,self.tick);put64(&mut b,self.next);
        put32(&mut b,self.journal.len() as u32);for r in &self.journal{request_bytes(&mut b,r);}
        put32(&mut b,self.pending.len() as u32);
        for p in self.pending.values(){put64(&mut b,p.id);put32(&mut b,p.due);put32(&mut b,p.actor.0);encode_command(&mut b,&p.command);}
        put32(&mut b,self.cancelled.len() as u32);for id in &self.cancelled{put64(&mut b,*id);}
        b.extend(world_bytes(&self.engine));b
    }
    fn decode(b:&[u8])->Result<Self,String>{
        if b.len()>4*1024*1024||!b.starts_with(MAGIC){return Err("size/version".into())}
        let mut c=Cursor::new(b);c.set_position(8);
        let seed=u64read(&mut c)?;let mut k=Self::new(seed);k.tick=u32read(&mut c)?;k.next=u64read(&mut c)?;
        if k.next==0||k.tick>120{return Err("range".into())}
        for _ in 0..count(&mut c)?{
            let r=read_request(&mut c)?;
            if k.engine.receipts.contains_key(&r.id){return Err("duplicate request".into())}
            k.engine.submit(r.clone());k.journal.push(r);
        }
        for _ in 0..count(&mut c)?{
            let id=u64read(&mut c)?;let due=u32read(&mut c)?;let actor=Person(u32read(&mut c)?);let command=decode_command(&mut c)?;
            if k.pending.insert(id,Pending{id,due,actor,command}).is_some(){return Err("duplicate pending".into())}
            k.heap.push(Reverse((due,id)));
        }
        for _ in 0..count(&mut c)?{if !k.cancelled.insert(u64read(&mut c)?){return Err("duplicate cancelled".into())}}
        // Recompute complete canonical state from actual journal; compare all bytes.
        if !k.invariant()||k.encode()!=b{return Err("state mismatch or noncanonical encoding".into())}
        Ok(k)
    }
}
fn main(){
    assert_eq!(philox([0;4],[0;2]),[0x6627e8d5,0xe169c58d,0xbc57ac4c,0x9b00dbd8]);
    let dir=std::env::args().nth(1).expect("output directory");std::fs::create_dir_all(&dir).unwrap();
    let(mut executed,mut refused,mut cancelled,mut pending)=(0usize,0usize,0usize,0usize);
    for seed in 1..=30u64{
        let mut a=Kernel::new(seed);a.bootstrap();let mut b=a.clone();
        for t in 1..=120{
            a.tick_once();b.tick_once();
            if [17,60,101].contains(&t){
                let bytes=b.encode();let path=std::path::Path::new(&dir).join("checkpoint.bin");
                std::fs::write(&path,&bytes).unwrap();
                b=Kernel::decode(&std::fs::read(path).unwrap()).unwrap();
                assert_eq!(b.encode(),bytes);
                let mut bad=bytes.clone();bad[0]^=1;assert!(Kernel::decode(&bad).is_err());
                assert!(Kernel::decode(&bytes[..bytes.len()-1]).is_err());
                let mut bad=bytes.clone();bad.push(0);assert!(Kernel::decode(&bad).is_err());
                let mut bad=bytes.clone();let last=bad.len()-1;bad[last]^=1;assert!(Kernel::decode(&bad).is_err());
            }
        }
        assert!(a.invariant());assert!(b.invariant());let bytes=a.encode();assert_eq!(bytes,b.encode());
        assert_eq!(a.engine,b.engine);a.engine.world.invariant();
        let n=a.journal.len();let rejected=n-a.engine.world.version as usize;
        executed+=n;refused+=rejected;cancelled+=a.cancelled.len();pending+=a.pending.len();
        println!("CASE\t{}\t{}\t{}\t{}\t{}\t{}",seed,n,rejected,a.cancelled.len(),a.pending.len(),bytes.len());
        std::fs::write(std::path::Path::new(&dir).join(format!("state-{seed:03}.bin")),bytes).unwrap();
    }
    println!("RD01G_PASS\t30\t90\t360\t{}\t{}\t{}\t{}",executed,refused,cancelled,pending);
}
