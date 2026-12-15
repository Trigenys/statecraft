//! Infrastructure candidate using actual Petgraph Dijkstra, deterministic edge ID tie break.
use petgraph::{graph::DiGraph,algo::dijkstra};
use std::collections::{BTreeMap,BTreeSet};
#[derive(Clone,Copy,Debug,PartialEq,Eq)]
pub enum Mode{Road,Rail,Sea}
#[derive(Clone,Copy,Debug,PartialEq,Eq)]
pub struct Link{pub id:u64,pub from:u64,pub to:u64,pub mode:Mode,pub days:u32,pub tariff:u64,pub capacity:u64,pub open:bool}
#[derive(Clone,Debug,PartialEq,Eq)]
pub struct Route{pub edges:Vec<u64>,pub days:u64,pub tariff:u64,pub capacity:u64}
pub fn route(links:&[Link],from:u64,to:u64)->Result<Option<Route>,&'static str>{
 if from==to{return Err("same terminal");}
 if links.len()>100000{return Err("network too large");}
 let mut ids=BTreeSet::new();let mut vertices=BTreeSet::from([from,to]);
 for l in links{
  if l.id==0||l.from==l.to||l.days==0||!ids.insert(l.id){return Err("invalid link");}
  vertices.insert(l.from);vertices.insert(l.to);
 }
 // Reverse graph: distances from every node to destination. Positive weights
 // guarantee greedy reconstruction strictly descends the distance labels.
 let mut g=DiGraph::<u64,u64>::new();let mut nodes=BTreeMap::new();
 for v in vertices{nodes.insert(v,g.add_node(v));}
 let mut sorted=links.to_vec();sorted.sort_by_key(|l|l.id);
 for l in &sorted{if l.open&&l.capacity>0{g.add_edge(nodes[&l.to],nodes[&l.from],u64::from(l.days));}}
 let dist=dijkstra(&g,nodes[&to],None,|e|*e.weight());
 let Some(&days)=dist.get(&nodes[&from])else{return Ok(None)};
 let mut pos=from;let mut edges=Vec::new();let mut tariff=0u64;let mut capacity=u64::MAX;
 while pos!=to{
  let d=dist[&nodes[&pos]];
  let l=sorted.iter().find(|l|l.from==pos&&l.open&&l.capacity>0&&dist.get(&nodes[&l.to]).is_some_and(|x|x.checked_add(u64::from(l.days))==Some(d))).ok_or("route reconstruction")?;
  tariff=tariff.checked_add(l.tariff).ok_or("tariff overflow")?;
  capacity=capacity.min(l.capacity);edges.push(l.id);pos=l.to;
 }
 Ok(Some(Route{edges,days,tariff,capacity}))
}
#[cfg(test)]
mod tests{
 use super::*;
 fn link(id:u64,from:u64,to:u64,days:u32,capacity:u64)->Link{Link{id,from,to,mode:Mode::Road,days,tariff:2,capacity,open:true}}
 #[test]fn shortest_and_outage(){
  let mut l=[link(1,0,1,1,10),link(2,1,3,1,8),link(3,0,3,4,20)];
  assert_eq!(route(&l,0,3).unwrap().unwrap(),Route{edges:vec![1,2],days:2,tariff:4,capacity:8});
  l[1].open=false;assert_eq!(route(&l,0,3).unwrap().unwrap().edges,vec![3]);l[2].capacity=0;assert_eq!(route(&l,0,3).unwrap(),None);
 }
 #[test]fn stable_ties(){
  let l=[link(9,0,2,1,10),link(2,0,1,1,10),link(8,2,3,1,10),link(7,1,3,1,10)];
  let a=route(&l,0,3).unwrap().unwrap();let mut r=l;r.reverse();assert_eq!(a,route(&r,0,3).unwrap().unwrap());assert_eq!(a.edges,vec![2,7]);
  assert!(route(&[l[0],l[0]],0,3).is_err());
 }
}

// Lossless directed capacity model, not an AC/DC electrical load flow.
#[derive(Clone,Copy,Debug,PartialEq,Eq)]
pub struct PowerLine{pub id:u64,pub from:u64,pub to:u64,pub capacity:u64,pub open:bool}
#[derive(Clone,Debug,PartialEq,Eq)]
pub struct PowerReport{pub served:u64,pub unserved:u64,pub consumers:BTreeMap<u64,u64>}
pub fn power(lines:&[PowerLine],generation:&[(u64,u64)],demand:&[(u64,u64)])->Result<PowerReport,&'static str>{
 use petgraph::algo::ford_fulkerson;
 let mut vertices=BTreeSet::new();let mut ids=BTreeSet::new();
 for l in lines{if l.id==0||l.from==l.to||!ids.insert(l.id){return Err("invalid power line");}vertices.extend([l.from,l.to]);}
 let mut gen=BTreeMap::new();let mut load=BTreeMap::new();
 for &(n,q) in generation{if gen.insert(n,q).is_some(){return Err("duplicate generator bus");}vertices.insert(n);}
 for &(n,q) in demand{if load.insert(n,q).is_some(){return Err("duplicate load bus");}vertices.insert(n);}
 let total=load.values().try_fold(0u64,|a,&v|a.checked_add(v).ok_or("demand overflow"))?;
 gen.values().try_fold(0u64,|a,&v|a.checked_add(v).ok_or("generation overflow"))?;
 let mut g=DiGraph::<(),u64>::new();let source=g.add_node(());let sink=g.add_node(());
 let mut nodes=BTreeMap::new();for n in vertices{nodes.insert(n,g.add_node(()));}
 let mut sorted=lines.to_vec();sorted.sort_by_key(|l|l.id);
 for l in sorted{if l.open&&l.capacity>0{g.add_edge(nodes[&l.from],nodes[&l.to],l.capacity);}}
 for (n,q) in gen{g.add_edge(source,nodes[&n],q);}
 let mut edges=BTreeMap::new();for(n,q)in load{edges.insert(n,g.add_edge(nodes[&n],sink,q));}
 let(served,flows)=ford_fulkerson(&g,source,sink);
 let consumers=edges.into_iter().map(|(n,e)|(n,flows[e.index()])).collect();
 Ok(PowerReport{served,unserved:total-served,consumers})
}
#[cfg(test)]mod power_tests{
 use super::*;
 #[test]fn bottleneck_and_blackout(){
  let mut lines=[PowerLine{id:1,from:1,to:2,capacity:70,open:true},PowerLine{id:2,from:2,to:3,capacity:50,open:true}];
  let p=power(&lines,&[(1,100)],&[(2,20),(3,60)]).unwrap();
  assert_eq!((p.served,p.unserved),(70,10));assert_eq!(p.consumers.values().sum::<u64>(),70);
  lines[0].open=false;assert_eq!(power(&lines,&[(1,100)],&[(2,20),(3,60)]).unwrap().served,0);
  assert!(power(&lines,&[(1,100),(1,10)],&[]).is_err());
 }
}

// Scenario-wide delivery loss allowance; not a physical electrical load-flow.
pub fn power_with_loss(lines:&[PowerLine],generation:&[(u64,u64)],demand:&[(u64,u64)],loss_bp:u16)->Result<(PowerReport,u64),&'static str>{
 if loss_bp>=10000{return Err("invalid loss");}
 let efficiency=10000-u128::from(loss_bp);
 let gross=demand.iter().map(|&(n,q)|{
  let needed=(u128::from(q)*10000).div_ceil(efficiency);
  Ok((n,u64::try_from(needed).map_err(|_|"gross demand overflow")?))
 }).collect::<Result<Vec<_>,&'static str>>()?;
 let p=power(lines,generation,&gross)?;
 let mut served=0u64;let mut total=0u64;let mut consumers=BTreeMap::new();
 for &(n,q) in demand{
  let delivered=u64::try_from(u128::from(p.consumers[&n])*efficiency/10000).map_err(|_|"delivery overflow")?.min(q);
  served=served.checked_add(delivered).ok_or("delivery overflow")?;
  total=total.checked_add(q).ok_or("demand overflow")?;
  consumers.insert(n,delivered);
 }
 Ok((PowerReport{served,unserved:total-served,consumers},p.served-served))
}
#[cfg(test)]mod loss_tests{
 use super::*;
 #[test]fn loss_conservation(){
  let l=[PowerLine{id:1,from:1,to:2,capacity:100,open:true}];
  let(p,loss)=power_with_loss(&l,&[(1,100)],&[(2,100)],1000).unwrap();
  assert_eq!((p.served,p.unserved,loss),(90,10,10));
  assert!(power_with_loss(&l,&[(1,100)],&[(2,100)],10000).is_err());
 }
}
