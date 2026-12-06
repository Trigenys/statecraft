//! Experimental simulation composition; not the production game engine.
mod codec;
use codec::*;
use institution_engine::*;
use stochastic_engine::bounded;
use scheduler::Scheduler;
use std::collections::{BTreeMap,BTreeSet};
use std::io::Cursor;
const MAGIC:&[u8;8]=b"SCG00001";
const MAX_ROWS:u32=20000;
#[derive(Clone,Debug,PartialEq,Eq)]
struct Pending { id:u64, due:u32, actor:Person, command:Command }
#[derive(Clone)]
pub struct Kernel {
    seed:u64,tick:u32,next:u64, engine:Engine,
    pending:BTreeMap<u64,Pending>, heap:Scheduler,
    journal:Vec<Request>, cancelled:BTreeSet<u64>,
}
impl Kernel{
    pub fn events(&self)->Result<Vec<domain_events::Envelope>, &'static str>{domain_events::project(&self.journal,&self.engine)}
    pub fn event_bytes(&self)->Result<Vec<u8>, &'static str>{Ok(domain_events::canonical(&self.events()?))}
    pub fn engine(&self)->&Engine{&self.engine}
    pub fn counts(&self)->(usize,usize,usize,usize){let n=self.journal.len();(n,n-self.engine.world().version as usize,self.cancelled.len(),self.pending.len())}
    pub fn new(seed:u64)->Self{
        Self{seed,tick:0,next:1,engine:Engine::new(),pending:BTreeMap::new(),heap:Scheduler::default(),journal:Vec::new(),cancelled:BTreeSet::new()}
    }
    fn alloc(&mut self)->u64{let id=self.next;self.next=self.next.checked_add(1).unwrap();id}
    fn issue(&mut self,actor:u32,command:Command)->Receipt{
        let id=self.alloc();
        self.execute(id,Person(actor),command)
    }
    fn execute(&mut self,id:u64,actor:Person,command:Command)->Receipt{
        let r=Request{id,version:self.engine.world().version,actor,command};
        let out=self.engine.submit(r.clone());self.journal.push(r);out
    }
    fn schedule(&mut self,due:u32,actor:Person,command:Command)->u64{
        assert!(due>self.tick);let id=self.alloc();
        self.pending.insert(id,Pending{id,due,actor,command});self.heap.push(due,id);id
    }
    fn cancel(&mut self,id:u64){
        if self.pending.remove(&id).is_some(){assert!(self.cancelled.insert(id));}
    }
    fn advance_clock(&mut self){
        self.tick+=1;let t=self.tick;
        while let Some(id)=self.heap.pop_due(t){
            if let Some(p)=self.pending.remove(&id){self.execute(id,p.actor,p.command);}
        }
    }
    pub fn tick_once(&mut self){
        self.advance_clock();let t=self.tick;
        // External synthetic proposal generation with fixed coordinate domains.
        for slot in 0..8{
            let due=t+1+bounded(self.seed,t,slot,1,7);
            let actor=match bounded(self.seed,t,slot,2,4){0=>1,1=>6,_=>2};
            let amount=1+u64::from(bounded(self.seed,t,slot,3,200));
            let id=self.schedule(due,Person(actor),Command::Transfer{bill:1,amount});
            if bounded(self.seed,t,slot,4,11)==0{self.cancel(id);}
        }
        self.engine.world().invariant();
    }
    // Manual sandbox APIs preserve the qualified snapshot format. Limit the tutorial to 120 days
    // and 10,000 allocated commands so all admitted states remain within decoder bounds.
    pub fn current_tick(&self)->u32{self.tick}
    pub fn player_command(&mut self,actor:u32,command:Command)->Result<Receipt,String>{
        if self.next>10_000{return Err("session command limit".into())}
        Ok(self.issue(actor,command))
    }
    pub fn schedule_player(&mut self,actor:u32,command:Command,delay:u32)->Result<u64,String>{
        if self.next>10_000{return Err("session command limit".into())}
        if delay==0||self.tick.checked_add(delay).is_none_or(|t|t>120){return Err("deadline outside session".into())}
        // Authority and budget are evaluated at execution time, not admission.
        Ok(self.schedule(self.tick+delay,Person(actor),command))
    }
    pub fn advance_days(&mut self,days:u32)->Result<(),String>{
        if days==0||self.tick.checked_add(days).is_none_or(|t|t>120){return Err("day outside session".into())}
        for _ in 0..days{self.advance_clock();self.engine.world().invariant();}
        Ok(())
    }
    pub fn bootstrap(&mut self){
        use Command::*;
        for(a,c)in [(3,Propose{bill:1,amount:9000}),(3,Vote{bill:1,yes:true}),(4,Vote{bill:1,yes:true}),(1,Enact{bill:1}),(1,Appoint{person:Person(6)})]{
            assert!(matches!(self.issue(a,c),Receipt::Accepted(_)));
        }
    }
    pub fn invariant(&self)->bool{
        let mut ids=BTreeSet::new();
        for r in &self.journal{if r.id==0||r.id>=self.next||!ids.insert(r.id){return false}}
        for p in self.pending.values(){if p.due<=self.tick||p.id==0||p.id>=self.next||!ids.insert(p.id){return false}}
        for &id in &self.cancelled{if id==0||id>=self.next||!ids.insert(id){return false}}
        ids.len() as u64==self.next-1 && self.engine.receipts().len()==self.journal.len()
    }
    pub fn encode(&self)->Vec<u8>{
        let mut b=MAGIC.to_vec();put64(&mut b,self.seed);put32(&mut b,self.tick);put64(&mut b,self.next);
        put32(&mut b,self.journal.len() as u32);for r in &self.journal{request_bytes(&mut b,r);}
        put32(&mut b,self.pending.len() as u32);
        for p in self.pending.values(){put64(&mut b,p.id);put32(&mut b,p.due);put32(&mut b,p.actor.0);encode_command(&mut b,&p.command);}
        put32(&mut b,self.cancelled.len() as u32);for id in &self.cancelled{put64(&mut b,*id);}
        b.extend(world_bytes(&self.engine));b
    }
    pub fn decode(b:&[u8])->Result<Self,String>{
        if b.len()>4*1024*1024||!b.starts_with(MAGIC){return Err("size/version".into())}
        let mut c=Cursor::new(b);c.set_position(8);
        let seed=u64read(&mut c)?;let mut k=Self::new(seed);k.tick=u32read(&mut c)?;k.next=u64read(&mut c)?;
        if k.next==0||k.tick>120{return Err("range".into())}
        for _ in 0..count(&mut c)?{
            let r=read_request(&mut c)?;
            if k.engine.receipts().contains_key(&r.id){return Err("duplicate request".into())}
            k.engine.submit(r.clone());k.journal.push(r);
        }
        for _ in 0..count(&mut c)?{
            let id=u64read(&mut c)?;let due=u32read(&mut c)?;let actor=Person(u32read(&mut c)?);let command=decode_command(&mut c)?;
            if k.pending.insert(id,Pending{id,due,actor,command}).is_some(){return Err("duplicate pending".into())}
            k.heap.push(due,id);
        }
        for _ in 0..count(&mut c)?{if !k.cancelled.insert(u64read(&mut c)?){return Err("duplicate cancelled".into())}}
        // Recompute complete canonical state from actual journal; compare all bytes.
        if !k.invariant()||k.encode()!=b{return Err("state mismatch or noncanonical encoding".into())}
        Ok(k)
    }
}
