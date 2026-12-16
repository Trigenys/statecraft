//! Synthetic influence network candidate using the existing Petgraph dependency.
//! Adaptation of the CSR/signed edge approach in govSim UGS simulator-net.
//! No voter targeting, no population calibration, no authority or memory mutation.
use petgraph::graph::{DiGraph,NodeIndex};
use petgraph::visit::EdgeRef;
use petgraph::Direction::Incoming;
use std::collections::{BTreeMap,BTreeSet};

#[derive(Debug,Clone,PartialEq,Eq)]
pub struct Citizen { pub id:String,pub opinion:i32,pub exposed:bool }
#[derive(Debug,Clone,PartialEq,Eq)]
pub struct Link { pub from:String,pub to:String,pub weight:i32 }

/// Simultaneous fixed-point propagation of observed, fictional opinions.
/// Signed weights use basis points; total incoming magnitude normalizes pressure.
/// Unexposed/dead/missing actors may not transmit or receive; caller supplies live audience.
pub fn step(citizens:&[Citizen],links:&[Link],rate:i32)->Result<BTreeMap<String,i32>, &'static str>{
    if !(0..=10000).contains(&rate) {return Err("invalid rate")}
    let mut g:DiGraph<&Citizen,i32>=DiGraph::new();
    let mut ids:BTreeMap<&str,NodeIndex>=BTreeMap::new();
    let mut ordered:Vec<_>=citizens.iter().collect();
    ordered.sort_by(|a,b|a.id.cmp(&b.id));
    for c in ordered{
        if c.id.is_empty()||!(0..=10000).contains(&c.opinion)||ids.contains_key(c.id.as_str()){return Err("invalid actor")}
        ids.insert(c.id.as_str(),g.add_node(c));
    }
    let mut seen=BTreeSet::new();
    for l in links{
        if l.from==l.to||!(-10000..=10000).contains(&l.weight)||!seen.insert((&l.from,&l.to)){return Err("invalid edge")}
        let a=*ids.get(l.from.as_str()).ok_or("unknown source")?;
        let b=*ids.get(l.to.as_str()).ok_or("unknown target")?;
        g.add_edge(a,b,l.weight);
    }
    let mut out=BTreeMap::new();
    for (id,&idx) in &ids{
        let c=g[idx];
        let mut sum:i128=0;let mut norm:i128=0;
        if c.exposed{
            for edge in g.edges_directed(idx,Incoming){
                let source=g[edge.source()];
                if !source.exposed{continue}
                let weight=*edge.weight() as i128;
                sum+=weight*(source.opinion-c.opinion) as i128;
                norm+=weight.abs();
            }
        }
        let delta=if norm==0{0}else{(sum*rate as i128)/(norm*10000)};
        out.insert((*id).to_string(),(c.opinion as i128+delta).clamp(0,10000) as i32);
    }
    Ok(out)
}

#[cfg(test)]
mod tests{
    use super::*;
    fn c(id:&str,opinion:i32,exposed:bool)->Citizen{Citizen{id:id.into(),opinion,exposed}}
    fn l(from:&str,to:&str,weight:i32)->Link{Link{from:from.into(),to:to.into(),weight}}
    #[test]fn simultaneous_signed_and_isolated(){
        let a=vec![c("a",8000,true),c("b",4000,true),c("c",6000,true),c("d",0,false)];
        let links=vec![l("a","b",10000),l("b","c",-10000),l("d","a",10000),l("a","d",10000)];
        let actual=step(&a,&links,5000).unwrap();
        assert_eq!(actual.values().copied().collect::<Vec<_>>(),vec![8000,6000,7000,0]);
        let mut reversed=a.clone();reversed.reverse();
        let mut edges=links.clone();edges.reverse();
        assert_eq!(actual,step(&reversed,&edges,5000).unwrap());
    }
    #[test]fn invalid_edges_and_bounds(){
        let a=vec![c("a",0,true),c("b",10000,true)];
        assert_eq!(step(&a,&[l("b","a",-10000)],10000).unwrap()["a"],0);
        assert!(step(&a,&[l("a","a",1)],100).is_err());
        assert!(step(&a,&[l("a","b",1),l("a","b",2)],100).is_err());
        assert!(step(&a,&[l("a","x",1)],100).is_err());
        assert!(step(&a,&[],10001).is_err());
    }
    #[test]fn sparse_chain_10000(){
        let actors:Vec<_>=(0..10000).map(|i|c(&format!("a{i:05}"),if i%2==0{0}else{10000},true)).collect();
        let links:Vec<_>=(1..10000).map(|i|l(&format!("a{:05}",i-1),&format!("a{i:05}"),10000)).collect();
        let r=step(&actors,&links,5000).unwrap();
        assert_eq!(r.len(),10000);assert_eq!(r["a00000"],0);assert_eq!(r["a09999"],5000);
    }
}
