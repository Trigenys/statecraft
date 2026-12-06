pub fn philox(mut c: [u32;4], mut k: [u32;2]) -> [u32;4] {
    for _ in 0..10 {
        let p=0xD2511F53u64*u64::from(c[0]);
        let q=0xCD9E8D57u64*u64::from(c[2]);
        c=[(q>>32) as u32^c[1]^k[0],q as u32,(p>>32) as u32^c[3]^k[1],p as u32];
        k[0]=k[0].wrapping_add(0x9E3779B9);
        k[1]=k[1].wrapping_add(0xBB67AE85);
    }
    c
}
// Domain and attempt are separate counter words; slot is a stable per-tick proposal identity.
pub fn bounded(seed:u64,tick:u32,slot:u32,domain:u32,n:u32)->u32{
    assert!(n>0);
    let limit=(1u64<<32)-(1u64<<32)%u64::from(n);
    for attempt in 0..1024u32{
        let x=philox([tick,slot,domain,attempt],[seed as u32,(seed>>32) as u32])[0];
        if u64::from(x)<limit{return x%n;}
    }
    panic!("draw attempt cap")
}

#[cfg(test)] mod tests { use super::*; #[test] fn known_vector(){assert_eq!(philox([0;4],[0;2]),[0x6627e8d5,0xe169c58d,0xbc57ac4c,0x9b00dbd8]);} #[test] fn bounded_range(){for i in 0..1000{assert!(bounded(42,1,i,3,7)<7);}} }
