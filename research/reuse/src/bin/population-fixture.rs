use statecraft_reuse_qualification::demography::fixture;
fn main(){
    let args:Vec<_>=std::env::args().skip(1).map(|s|s.parse::<u64>().expect("integer cohort")).collect();
    let totals:[u64;4]=args.try_into().expect("four cohorts");
    for p in fixture(totals).expect("valid fixture"){
        println!("{}",p.iter().map(|c|format!("{}:{}",c.total,c.named)).collect::<Vec<_>>().join(","));
    }
}
