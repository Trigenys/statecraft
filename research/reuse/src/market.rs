//! Selective adaptation of OpenVic-Simulation GoodMarket.cpp (MIT).
//! Copyright (c) 2023-present OpenVicProject; notice in ../licenses/openvic-MIT.txt.
//! Pinned 9abb9e0e154dc215157695eacd95182295db72d7.
//! Integer, single-good, single-currency, pure proposed clearing; no settlement authority.
#[derive(Clone,Copy,Debug,PartialEq,Eq)]
pub struct Buy {pub id:u64,pub demand:u64,pub budget:u64}
#[derive(Clone,Copy,Debug,PartialEq,Eq)]
pub struct Sell {pub id:u64,pub supply:u64}
#[derive(Clone,Copy,Debug,PartialEq,Eq)]
pub struct Fill {pub id:u64,pub quantity:u64,pub money:u128}
#[derive(Clone,Debug,PartialEq,Eq)]
pub struct Clearing {pub price:u64,pub quantity:u64,pub buyers:Vec<Fill>,pub sellers:Vec<Fill>}
#[derive(Clone,Copy,Debug)]
pub struct PriceRule {pub floor:u64,pub ceiling:u64,pub step:u64}
fn sum(v:&[(u64,u64)])->Result<u64,&'static str>{
    v.iter().try_fold(0u64,|acc,(_,x)|acc.checked_add(*x).ok_or("quantity overflow"))
}
fn unique(v:&[(u64,u64)])->bool{v.windows(2).all(|p|p[0].0!=p[1].0)}
// OpenVic shares scarce stock according to purchasing power and caps at requested amount.
// Statecraft uses affordable quantity as the weight, exact u128 arithmetic, deterministic
// largest remainder by order ID. No upstream country/import priority or fixed-point drift.
fn allocate(weights:&[(u64,u64)],amount:u64)->Result<Vec<(u64,u64)>,&'static str>{
    let total=sum(weights)?;
    if amount>total{return Err("allocation exceeds capacity");}
    if total==0{return Ok(weights.iter().map(|(id,_)|(*id,0)).collect());}
    let mut ranked:Vec<_>=weights.iter().map(|&(id,cap)|{
        let product=u128::from(cap)*u128::from(amount);
        (id,(product/u128::from(total)) as u64,product%u128::from(total),cap)
    }).collect();
    let assigned=ranked.iter().map(|x|x.1).sum::<u64>();
    let left=amount-assigned;
    ranked.sort_by(|a,b|b.2.cmp(&a.2).then(a.0.cmp(&b.0)));
    for row in ranked.iter_mut().take(usize::try_from(left).map_err(|_|"allocation count")?){
        if row.1>=row.3{return Err("remainder exceeds capacity");}
        row.1+=1;
    }
    ranked.sort_by_key(|x|x.0);
    let out:Vec<_>=ranked.iter().map(|r|(r.0,r.1)).collect();
    if sum(&out)?!=amount{return Err("allocation conservation");}
    Ok(out)
}
pub fn clear(current:u64,rule:PriceRule,buys:&[Buy],sells:&[Sell])->Result<Clearing,&'static str>{
    if rule.floor==0||rule.floor>rule.ceiling||current<rule.floor||current>rule.ceiling||rule.step==0{return Err("invalid price rule");}
    let mut b:Vec<_>=buys.iter().map(|x|(x.id,x.demand.min(x.budget/current))).collect();
    let mut s:Vec<_>=sells.iter().map(|x|(x.id,x.supply)).collect();
    b.sort_unstable_by_key(|x|x.0);s.sort_unstable_by_key(|x|x.0);
    if !unique(&b)||!unique(&s){return Err("duplicate order ID");}
    let demand=sum(&b)?;let supply=sum(&s)?;
    // Bounded price movement adapted from GoodMarket::update_next_price_limits.
    let price=if demand>supply{current.saturating_add(rule.step).min(rule.ceiling)}
        else if demand<supply{current.saturating_sub(rule.step).max(rule.floor)}else{current};
    let mut affordable:Vec<_>=buys.iter().map(|x|(x.id,x.demand.min(x.budget/price))).collect();
    affordable.sort_unstable_by_key(|x|x.0);
    let quantity=sum(&affordable)?.min(supply);
    let fill=|rows:Vec<(u64,u64)>|rows.into_iter().map(|(id,quantity)|Fill{id,quantity,money:u128::from(quantity)*u128::from(price)}).collect::<Vec<_>>();
    let buyers=fill(allocate(&affordable,quantity)?);
    let sellers=fill(allocate(&s,quantity)?);
    let debit=buyers.iter().map(|f|f.money).sum::<u128>();
    let credit=sellers.iter().map(|f|f.money).sum::<u128>();
    if debit!=credit||debit!=u128::from(quantity)*u128::from(price){return Err("unbalanced proposed settlement");}
    Ok(Clearing{price,quantity,buyers,sellers})
}
#[cfg(test)]
mod tests{
    use super::*;
    use proptest::prelude::*;
    const R:PriceRule=PriceRule{floor:50,ceiling:150,step:10};
    #[test]fn scarcity(){
        let b=[Buy{id:2,demand:60,budget:6600},Buy{id:1,demand:60,budget:6600}];
        let s=[Sell{id:7,supply:60},Sell{id:8,supply:30}];
        let c=clear(100,R,&b,&s).unwrap();
        assert_eq!((c.price,c.quantity),(110,90));
        assert_eq!(c.buyers.iter().map(|x|x.quantity).collect::<Vec<_>>(),[45,45]);
        assert_eq!(c.sellers.iter().map(|x|x.quantity).collect::<Vec<_>>(),[60,30]);
        assert_eq!(c,clear(100,R,&[b[1],b[0]],&[s[1],s[0]]).unwrap());
    }
    #[test]fn budget_and_ties(){
        let b=[Buy{id:9,demand:10,budget:110},Buy{id:2,demand:10,budget:110},Buy{id:1,demand:100,budget:0}];
        let c=clear(100,R,&b,&[Sell{id:3,supply:1}]).unwrap();
        assert_eq!(c.price,110);assert_eq!(c.buyers.iter().map(|x|x.quantity).collect::<Vec<_>>(),[0,1,0]);
        assert_eq!(c.quantity,1);
    }
    #[test]fn empty_bounds_and_invalid(){
        assert_eq!(clear(50,R,&[],&[Sell{id:1,supply:5}]).unwrap().price,50);
        assert_eq!(clear(100,R,&[],&[]).unwrap().quantity,0);
        assert!(clear(0,R,&[],&[]).is_err());
        assert!(clear(100,R,&[],&[Sell{id:1,supply:1},Sell{id:1,supply:1}]).is_err());
        assert!(clear(100,R,&[],&[Sell{id:1,supply:u64::MAX},Sell{id:2,supply:1}]).is_err());
    }
    proptest!{
        #[test]fn conservation(d1 in 0u64..10000,d2 in 0u64..10000,b1 in 0u64..1000000,b2 in 0u64..1000000,s1 in 0u64..10000,s2 in 0u64..10000){
            let buys=[Buy{id:1,demand:d1,budget:b1},Buy{id:2,demand:d2,budget:b2}];
            let sells=[Sell{id:3,supply:s1},Sell{id:4,supply:s2}];
            let c=clear(100,R,&buys,&sells).unwrap();
            prop_assert!((50..=150).contains(&c.price));
            prop_assert_eq!(c.buyers.iter().map(|x|x.quantity).sum::<u64>(),c.quantity);
            prop_assert_eq!(c.sellers.iter().map(|x|x.quantity).sum::<u64>(),c.quantity);
            for (f,b) in c.buyers.iter().zip(buys){prop_assert!(f.quantity<=b.demand&&f.money<=u128::from(b.budget));}
            for (f,s) in c.sellers.iter().zip(sells){prop_assert!(f.quantity<=s.supply);}
            prop_assert_eq!(c.buyers.iter().map(|x|x.money).sum::<u128>(),c.sellers.iter().map(|x|x.money).sum::<u128>());
        }
    }
}
