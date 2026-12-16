//! Candidate named-population and household membership model (not canonical CA/PD schema).
use std::collections::{BTreeMap,BTreeSet};
use crate::demography::Cohort;
#[derive(Clone,Copy,Debug,PartialEq,Eq)]
pub struct Person{pub household:u64,pub cohort:usize,pub alive:bool}
#[derive(Clone,Debug,PartialEq,Eq)]
pub struct World{pub cohorts:[Cohort;8],pub people:BTreeMap<u64,Person>}
// index: country * 4 + territory * 2 + age class (minor=0, adult=1).
#[derive(Clone,Copy,Debug,PartialEq,Eq)]
pub enum Event{MoveHousehold{household:u64,territory:usize},Age{person:u64},Death{person:u64}}
impl World{
    pub fn validate(&self)->Result<(),&'static str>{
        let mut named=[0u64;8];let mut locations=BTreeMap::new();
        for p in self.people.values(){
            if p.cohort>=8||p.household==0{return Err("invalid person");}
            if !p.alive{continue;}
            named[p.cohort]=named[p.cohort].checked_add(1).ok_or("overflow")?;
            if locations.insert(p.household,p.cohort/2).is_some_and(|old|old!=p.cohort/2){return Err("split household");}
        }
        for (c,n) in self.cohorts.iter().zip(named){if c.named!=n||c.total<n{return Err("named reconciliation");}}
        self.population().ok_or("overflow")?;Ok(())
    }
    pub fn population(&self)->Option<u64>{self.cohorts.iter().try_fold(0u64,|a,c|a.checked_add(c.total))}
    fn move_person(&mut self,id:u64,to:usize)->Result<(),&'static str>{
        let p=self.people.get_mut(&id).ok_or("unknown person")?;
        if !p.alive||to>=8||to==p.cohort{return Err("invalid move");}
        let from=p.cohort;
        self.cohorts[from].total=self.cohorts[from].total.checked_sub(1).ok_or("underflow")?;
        self.cohorts[from].named=self.cohorts[from].named.checked_sub(1).ok_or("underflow")?;
        self.cohorts[to].total=self.cohorts[to].total.checked_add(1).ok_or("overflow")?;
        self.cohorts[to].named=self.cohorts[to].named.checked_add(1).ok_or("overflow")?;
        p.cohort=to;Ok(())
    }
    pub fn apply(&mut self,e:Event)->Result<(),&'static str>{
        self.validate()?;let mut next=self.clone();let before=self.population().ok_or("overflow")?;
        match e{
            Event::MoveHousehold{household,territory}=>{
                if territory>=4{return Err("unknown territory");}
                let members:Vec<_>=next.people.iter().filter(|(_,p)|p.alive&&p.household==household).map(|(&id,p)|(id,p.cohort)).collect();
                if members.is_empty(){return Err("empty household");}
                for (id,old) in members{next.move_person(id,territory*2+old%2)?;}
            },
            Event::Age{person}=>{
                let p=next.people.get(&person).ok_or("unknown person")?;
                if p.cohort%2!=0{return Err("already adult");}
                next.move_person(person,p.cohort+1)?;
            },
            Event::Death{person}=>{
                let p=next.people.get_mut(&person).ok_or("unknown person")?;
                if !p.alive{return Err("already deceased");}
                p.alive=false;
                let c=&mut next.cohorts[p.cohort];
                c.total=c.total.checked_sub(1).ok_or("underflow")?;
                c.named=c.named.checked_sub(1).ok_or("underflow")?;
            }
        }
        next.validate()?;
        let expected=if matches!(e,Event::Death{..}){before.checked_sub(1)}else{Some(before)};
        if next.population()!=expected{return Err("population conservation");}
        *self=next;Ok(())
    }
    pub fn living_households(&self)->BTreeSet<u64>{self.people.values().filter(|p|p.alive).map(|p|p.household).collect()}
}
// Scenario parameter, not a measured national rate. Exact fractional carry across ticks.
pub fn rate_count(exposed:u64,basis_points:u16,carry:u16)->Result<(u64,u16),&'static str>{
    if basis_points>10000||carry>=10000{return Err("invalid rate");}
    let n=u128::from(exposed)*u128::from(basis_points)+u128::from(carry);
    Ok((u64::try_from(n/10000).map_err(|_|"overflow")?,(n%10000) as u16))
}
#[cfg(test)]
mod tests{
    use super::*;
    fn world()->World{
        let mut cohorts=[Cohort{total:100,named:0};8];cohorts[0].named=1;cohorts[1].named=2;
        World{cohorts,people:BTreeMap::from([(1,Person{household:10,cohort:0,alive:true}),(2,Person{household:10,cohort:1,alive:true}),(3,Person{household:11,cohort:1,alive:true})])}
    }
    #[test]fn named_household_cross_border_age_death(){
        let mut w=world();w.validate().unwrap();
        w.apply(Event::MoveHousehold{household:10,territory:2}).unwrap();
        assert_eq!(w.people[&1].cohort,4);assert_eq!(w.people[&2].cohort,5);assert_eq!(w.population(),Some(800));
        w.apply(Event::Age{person:1}).unwrap();assert_eq!(w.cohorts[5].named,2);
        w.apply(Event::Death{person:2}).unwrap();assert_eq!(w.population(),Some(799));
        assert!(!w.people[&2].alive);assert_eq!(w.living_households().len(),2);
        let before=w.clone();assert!(w.apply(Event::Death{person:2}).is_err());assert_eq!(before,w);
        w.apply(Event::Death{person:1}).unwrap();assert_eq!(w.living_households().len(),1);w.validate().unwrap();
    }
    #[test]fn invalid_changes_atomic(){
        let mut w=world();let old=w.clone();
        for e in [Event::Age{person:2},Event::MoveHousehold{household:10,territory:0},Event::MoveHousehold{household:99,territory:1},Event::Death{person:99}]{
            assert!(w.apply(e).is_err());assert_eq!(w,old);
        }
    }
    #[test]fn fractional_carry(){let mut carry=0;let mut count=0;for _ in 0..10{let(n,c)=rate_count(100,15,carry).unwrap();count+=n;carry=c;}assert_eq!((count,carry),(1,5000));}
}
