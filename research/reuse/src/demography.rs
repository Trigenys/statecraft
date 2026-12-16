//! Research-only cohort owner candidate. All counts are exact, no personal data.
#[derive(Clone,Copy,Debug,PartialEq,Eq)]
pub struct Cohort {pub total:u64,pub named:u64}
#[derive(Clone,Copy,Debug,PartialEq,Eq)]
pub enum Flow {Birth{to:usize,n:u64}, Death{from:usize,n:u64}, Transfer{from:usize,to:usize,n:u64}}
pub type Population=[Cohort;4];
pub fn total(p:&Population)->Option<u64>{p.iter().try_fold(0u64,|sum,c|sum.checked_add(c.total))}
pub fn apply(p:&mut Population,f:Flow)->Result<(), &'static str>{
    if p.iter().any(|c|c.named>c.total)||total(p).is_none(){return Err("invalid baseline");}
    let mut next=*p;
    let debit=|q:&mut Population,i:usize,n:u64|->Result<(), &'static str>{
        let c=q.get_mut(i).ok_or("unknown cohort")?;
        if n==0||n>c.total-c.named{return Err("invalid residual debit");}
        c.total-=n;Ok(())
    };
    let credit=|q:&mut Population,i:usize,n:u64|->Result<(), &'static str>{
        let c=q.get_mut(i).ok_or("unknown cohort")?;
        if n==0{return Err("zero flow");}
        c.total=c.total.checked_add(n).ok_or("overflow")?;Ok(())
    };
    match f {
        Flow::Birth{to,n}=>{if to%2!=0{return Err("birth requires minor cohort");}credit(&mut next,to,n)?;},
        Flow::Death{from,n}=>debit(&mut next,from,n)?,
        Flow::Transfer{from,to,n}=>{
            if from==to{return Err("same cohort");}
            // Permitted residual flows: migration within same age class,
            // or aging from minor to adult in same territory.
            if !(from%2==to%2||(from/2==to/2&&from%2==0&&to%2==1)){return Err("invalid transfer class");}
            debit(&mut next,from,n)?;credit(&mut next,to,n)?;
        }
    }
    let before=total(p).ok_or("overflow")?;
    let expected=match f {Flow::Birth{n,..}=>before.checked_add(n),Flow::Death{n,..}=>before.checked_sub(n),Flow::Transfer{..}=>Some(before)};
    if total(&next)!=expected||expected.is_none(){return Err("conservation failure");}
    *p=next;Ok(())
}
pub const FIXTURE_FLOWS:[Flow;5]=[
    Flow::Birth{to:0,n:12},Flow::Death{from:3,n:3},
    Flow::Transfer{from:0,to:2,n:7},Flow::Transfer{from:3,to:1,n:5},
    Flow::Transfer{from:2,to:3,n:8},
];
pub fn fixture(totals:[u64;4])->Result<Vec<Population>, &'static str>{
    let named=[3,8,2,7];
    let mut p=std::array::from_fn(|i|Cohort{total:totals[i],named:named[i]});
    let mut snapshots=vec![p];
    for f in FIXTURE_FLOWS{apply(&mut p,f)?;snapshots.push(p);}
    Ok(snapshots)
}
#[cfg(test)]
mod tests{
    use super::*;
    #[test]fn flow_conservation(){
        let s=fixture([400,600,300,700]).unwrap();
        assert_eq!(total(&s[5]),Some(2009));
        assert_eq!(s[5].map(|c|c.total),[405,605,299,700]);
        assert_eq!(s[5].map(|c|c.named),[3,8,2,7]);
    }
    #[test]fn rejects_atomically(){
        let mut p=[Cohort{total:10,named:4};4];let original=p;
        for f in [Flow::Death{from:0,n:7},Flow::Transfer{from:0,to:3,n:1},Flow::Transfer{from:0,to:9,n:1},Flow::Birth{to:1,n:1},Flow::Birth{to:0,n:0},Flow::Transfer{from:0,to:0,n:1}]{
            assert!(apply(&mut p,f).is_err());assert_eq!(p,original);
        }
    }
    #[test]fn overflow_atomic(){
        let mut p=[Cohort{total:u64::MAX,named:0},Cohort{total:0,named:0},Cohort{total:0,named:0},Cohort{total:0,named:0}];let original=p;
        assert!(apply(&mut p,Flow::Birth{to:0,n:1}).is_err());assert_eq!(p,original);
    }
}
