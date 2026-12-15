//! Isolated candidate adapter qualification; no production dependency.
use rust_decimal::Decimal;
pub fn balanced_minor_units(debit:i64,credit:i64)->bool {
    Decimal::new(debit,2)==Decimal::new(credit,2)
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
    proptest! {
        #[test] fn ledger_equal_minor_units(x in -1_000_000_000i64..1_000_000_000i64) {
            prop_assert!(balanced_minor_units(x,x));
            prop_assert!(!balanced_minor_units(x,x+1));
        }
    }
}
