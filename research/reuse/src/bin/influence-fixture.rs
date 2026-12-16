use statecraft_reuse_qualification::influence::{Citizen,Link,step};
use std::io::{BufRead,BufReader};
fn main(){
    let path=std::env::args().nth(1).expect("fixture");
    let mut actors=Vec::new();let mut edges=Vec::new();
    for line in BufReader::new(std::fs::File::open(path).expect("open fixture")).lines(){
        let line=line.expect("read");let v:Vec<_>=line.split('\t').collect();
        match v.as_slice(){
            ["actor",id,opinion,exposed]=>actors.push(Citizen{id:id.to_string(),opinion:opinion.parse().unwrap(),exposed:exposed.parse().unwrap()}),
            ["edge",from,to,weight]=>edges.push(Link{from:from.to_string(),to:to.to_string(),weight:weight.parse().unwrap()}),
            _=>panic!("invalid input"),
        }
    }
    for (id,value) in step(&actors,&edges,5000).expect("valid graph"){println!("{id}\t{value}");}
}
