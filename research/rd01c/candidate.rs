// RD-01C: experimental Rust scheduler, not production code.
use std::cmp::Reverse;
use std::collections::{BTreeMap, BinaryHeap, HashMap};
use std::io::{BufWriter, Write};
use std::{env, fs::File};

type Event = (u64, u32);
enum Queue {
    Heap(BinaryHeap<Reverse<Event>>),
    Bucket(BTreeMap<u64, BinaryHeap<Reverse<u32>>>),
}
impl Queue {
    fn add(&mut self, d: u64, id: u32) {
        match self {
            Self::Heap(q) => q.push(Reverse((d,id))),
            Self::Bucket(q) => q.entry(d).or_default().push(Reverse(id)),
        }
    }
    fn pop_due(&mut self, t: u64) -> Option<Event> {
        match self {
            Self::Heap(q) => {
                if q.peek()?.0.0 > t { return None; }
                q.pop().map(|x| x.0)
            }
            Self::Bucket(q) => {
                let mut first = q.first_entry()?;
                let d = *first.key();
                if d > t { return None; }
                let id = first.get_mut().pop()?.0;
                if first.get().is_empty() { first.remove_entry(); }
                Some((d,id))
            }
        }
    }
}
fn eid(i: u32) -> u32 { i.wrapping_mul(2654435761) }
fn deadline(i: u32, t: u64, dense: bool) -> u64 {
    t+1+if dense { (u64::from(i)*17)%31 } else { u64::from(eid(i)) }
}
fn philox(mut c: [u32;4], mut k: [u32;2]) -> [u32;4] {
    for _ in 0..10 {
        let p=0xD2511F53u64*u64::from(c[0]);
        let q=0xCD9E8D57u64*u64::from(c[2]);
        c=[(q>>32) as u32^c[1]^k[0],q as u32,(p>>32) as u32^c[3]^k[1],p as u32];
        k[0]=k[0].wrapping_add(0x9E3779B9);
        k[1]=k[1].wrapping_add(0xBB67AE85);
    }
    c
}
fn drain(q: &mut Queue, live: &mut HashMap<u32,u64>, t: u64, out: &mut impl Write) -> u64 {
    let mut executed=0;
    while let Some((d,id))=q.pop_due(t) {
        if live.get(&id)==Some(&d) {
            live.remove(&id);
            out.write_all(&d.to_le_bytes()).unwrap();
            out.write_all(&u64::from(id).to_le_bytes()).unwrap();
            executed+=1;
        }
    }
    executed
}
fn main() {
    assert_eq!(philox([0;4],[0;2]),[0x6627e8d5,0xe169c58d,0xbc57ac4c,0x9b00dbd8]);
    let a:Vec<_>=env::args().collect(); assert_eq!(a.len(),5);
    let n:u32=a[1].parse().unwrap(); assert!((1..=1_000_000).contains(&n));
    let dense=match a[2].as_str(){"dense"=>true,"sparse"=>false,_=>panic!("mode")};
    let mut q=match a[3].as_str(){"heap"=>Queue::Heap(BinaryHeap::new()),"bucket"=>Queue::Bucket(BTreeMap::new()),_=>panic!("algorithm")};
    let mut out=BufWriter::new(File::create(&a[4]).unwrap());
    let mut live=HashMap::new(); let(mut executed,mut cancelled,mut peak)=(0u64,0u64,0usize);
    for i in 0..n {
        let t=u64::from(i/10000);
        if i%10000==0 {executed+=drain(&mut q,&mut live,t,&mut out);}
        let d=deadline(i,t,dense); let id=eid(i);
        assert!(live.insert(id,d).is_none()); q.add(d,id);
        if i>=2500 && i%5==0 && live.remove(&eid(i-2500)).is_some(){cancelled+=1;}
        peak=peak.max(live.len());
    }
    executed+=drain(&mut q,&mut live,1u64<<40,&mut out);
    assert_eq!(executed+cancelled,u64::from(n)); assert!(live.is_empty());
    assert!(q.pop_due(u64::MAX).is_none()); out.flush().unwrap();
    println!("{},{},{}",executed,cancelled,peak);
}
