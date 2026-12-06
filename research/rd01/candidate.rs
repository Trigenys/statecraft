// Dependency-free Rust lab; canonical bytes are hashed by the Python harness.
#[derive(Clone, Debug)]
struct Event { at: u64, id: u64, from: usize, to: usize, amount: u64 }
#[derive(Clone, Debug)]
struct State { now: u64, next_id: u64, rng: [u32;2], balances: Vec<u64>, queue: Vec<Event> }
impl State {
    fn new(seed:u32,n:usize)->Self {
        assert!((2..=100000).contains(&n));
        Self { now:0,next_id:1,rng:[seed,seed^0x9e3779b9],balances:vec![1000;n],queue:Vec::new() }
    }
    fn draw(&mut self,stream:usize)->u32 {
        self.rng[stream]=self.rng[stream].wrapping_mul(1664525).wrapping_add(1013904223);
        self.rng[stream]
    }
    fn bounded(&mut self,stream:usize,n:u32)->u32 {
        assert!(n>0); let range=1u64<<32; let limit=range-range%(n as u64);
        loop { let v=self.draw(stream) as u64; if v<limit {return (v%(n as u64)) as u32;} }
    }
    fn schedule(&mut self,at:u64,from:usize,to:usize,amount:u64)->Result<u64,&'static str>{
        if at<self.now || from>=self.balances.len() || to>=self.balances.len() || from==to || amount==0 || self.next_id>=9007199254740991 {return Err("invalid event");}
        let id=self.next_id; self.next_id+=1; self.queue.push(Event{at,id,from,to,amount}); Ok(id)
    }
    fn cancel(&mut self,id:u64)->bool {
        if let Some(i)=self.queue.iter().position(|e|e.id==id){self.queue.remove(i);true}else{false}
    }
    fn advance(&mut self,target:u64){
        assert!(target>=self.now);self.queue.sort_by_key(|e|(e.at,e.id));
        let i=self.queue.partition_point(|e|e.at<=target);
        for e in self.queue.drain(..i){
            if self.balances[e.from]>=e.amount{
                self.balances[e.from]-=e.amount; self.balances[e.to]=self.balances[e.to].checked_add(e.amount).unwrap();
            }
        }
        self.now=target;
    }
    fn canonical(&self)->String{
        let mut q=self.queue.clone();q.sort_by_key(|e|(e.at,e.id));
        let balances=self.balances.iter().map(u64::to_string).collect::<Vec<_>>().join(",");
        let events=q.iter().map(|e|format!("{},{},{},{},{}",e.at,e.id,e.from,e.to,e.amount)).collect::<Vec<_>>().join(";");
        format!("{}|{}|{},{}|{}|{}",self.now,self.next_id,self.rng[0],self.rng[1],balances,events)
    }
    // Decoder is lab-only for trusted canonical bytes, not a production save format.
    fn restore(encoded:&str)->Self{
        let parts:Vec<_>=encoded.split('|').collect();assert_eq!(parts.len(),5);
        let nums=|s:&str|s.split(',').map(|x|x.parse::<u64>().unwrap()).collect::<Vec<_>>();
        let r=nums(parts[2]);let mut queue=Vec::new();
        if !parts[4].is_empty(){for row in parts[4].split(';'){let e=nums(row);queue.push(Event{at:e[0],id:e[1],from:e[2] as usize,to:e[3] as usize,amount:e[4]});}}
        Self{now:parts[0].parse().unwrap(),next_id:parts[1].parse().unwrap(),rng:[r[0] as u32,r[1] as u32],balances:nums(parts[3]),queue}
    }
}
fn experiment(seed:u32,n:usize,months:u64,restore:bool)->State{
    let mut s=State::new(seed,n);
    for m in 1..=months{
        let at=m*30;
        for i in 0..32{
            let from=s.bounded(0,n as u32) as usize;let offset=1+s.bounded(0,(n-1) as u32) as usize;
            let to=(from+offset)%n;let due=at+s.bounded(1,61) as u64;let amount=1+s.bounded(1,100) as u64;
            let id=s.schedule(due,from,to,amount).unwrap();if i%11==0{assert!(s.cancel(id));}
        }
        s.advance(at);
        if restore && m==months/2{s=State::restore(&s.canonical());}
    }
    s.advance(months*30+60);assert!(s.queue.is_empty());assert_eq!(s.balances.iter().sum::<u64>(),n as u64*1000);s
}
fn checks(){
    let mut s=State::new(1,3);assert_eq!([s.draw(0),s.draw(0),s.draw(0)],[1015568748,1586005467,2165703038]);
    let(mut a,mut b)=(State::new(7,3),State::new(7,3));a.draw(1);assert_eq!(a.draw(0),b.draw(0));
    a.balances=vec![10,0,0];a.schedule(1,0,1,10).unwrap();a.schedule(1,0,2,10).unwrap();a.advance(1);
    assert_eq!(a.balances,vec![0,10,0]);assert!(a.schedule(0,0,1,1).is_err());assert!(a.schedule(2,0,0,1).is_err());
    let id=a.schedule(2,1,2,5).unwrap();assert!(a.cancel(id));assert!(!a.cancel(id));a.advance(2);assert_eq!(a.balances,vec![0,10,0]);
}
fn main(){
    checks();
    for (n,months,seeds) in [(1000,120,100),(10000,360,10),(100000,1200,3)]{
        for seed in 1..=seeds{
            let a=experiment(seed,n,months,false);let b=experiment(seed,n,months,true);
            assert_eq!(a.canonical(),b.canonical());
            println!("{}\t{}\t{}\t{}",n,months,seed,a.canonical());
        }
    }
}
