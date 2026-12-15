//! Isolated candidate adapter qualification; no production dependency.
use rust_decimal::Decimal;
pub fn balanced_minor_units(debit:i64,credit:i64)->bool {
    Decimal::new(debit,2)==Decimal::new(credit,2)
}
#[derive(Clone,Copy,Debug,PartialEq,Eq)]
pub enum Intent { SeekBriefing, Negotiate, Observe }
#[derive(Clone,Copy,Debug)]
pub struct Observation {pub has_briefing:bool,pub negotiation_available:bool}
pub fn propose_intent(o:Observation)->Intent {
    use bonsai_bt::{Action,ActionArgs,Event,Failure,Success,Select,UpdateArgs,BT};
    let mut tree:BT<Intent,()>=BT::new(Select(vec![Action(Intent::SeekBriefing),Action(Intent::Negotiate),Action(Intent::Observe)]),());
    let event:Event=UpdateArgs{dt:0.0}.into();
    let mut result=Intent::Observe;
    let (status,_)=tree.tick(&event,&mut |args:ActionArgs<Event,Intent>,_| {
        let eligible=match args.action {Intent::SeekBriefing=>!o.has_briefing,Intent::Negotiate=>o.negotiation_available,Intent::Observe=>true};
        if eligible {result=*args.action;(Success,0.0)} else {(Failure,0.0)}
    }).expect("finite known behavior tree");
    assert_eq!(status,Success);
    result
}
#[cfg(test)]
mod tests {
    use super::*;
    use bonsai_bt::{Action,ActionArgs,Event,Success,UpdateArgs,BT};
    use proptest::prelude::*;
    #[test] fn exact_decimal(){assert!(balanced_minor_units(123,123));assert!(!balanced_minor_units(123,124));}
    #[test] fn behavior_intent_only(){
        let mut tree:BT<u8,()>=BT::new(Action(7u8), ());
        let event:Event=UpdateArgs{dt:0.1}.into();
        let mut intents=Vec::new();
        let (status,_)=tree.tick(&event,&mut |args:ActionArgs<Event,u8>,_|{
            intents.push(*args.action);(Success,0.0)
        }).unwrap();
        assert_eq!(status,Success);
        assert_eq!(intents,vec![7]);
    }
    #[test] fn deterministic_selection(){
        for has_briefing in [false,true] {
            for negotiation_available in [false,true] {
                let o=Observation{has_briefing,negotiation_available};
                let expected=if !has_briefing {Intent::SeekBriefing} else if negotiation_available {Intent::Negotiate} else {Intent::Observe};
                assert_eq!(propose_intent(o),expected);
                assert_eq!(propose_intent(o),propose_intent(o));
            }
        }
    }
    proptest! {
        #[test] fn ledger_equal_minor_units(x in -1_000_000_000i64..1_000_000_000i64) {
            prop_assert!(balanced_minor_units(x,x));
            prop_assert!(!balanced_minor_units(x,x+1));
        }
    }
}

pub mod demography;

pub mod market;
pub mod households;

pub mod infrastructure;

pub mod influence;
