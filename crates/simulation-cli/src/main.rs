use simulation_core::Kernel;
use stochastic_engine::philox;
fn main(){
    assert_eq!(philox([0;4],[0;2]),[0x6627e8d5,0xe169c58d,0xbc57ac4c,0x9b00dbd8]);
    let dir=std::env::args().nth(1).expect("output directory");std::fs::create_dir_all(&dir).unwrap();
    let(mut executed,mut refused,mut cancelled,mut pending)=(0usize,0usize,0usize,0usize);
    for seed in 1..=30u64{
        let mut a=Kernel::new(seed);a.bootstrap();let mut b=a.clone();
        for t in 1..=120{
            a.tick_once();b.tick_once();
            if [17,60,101].contains(&t){
                let events=b.event_bytes().unwrap();let bytes=b.encode();let path=std::path::Path::new(&dir).join("checkpoint.bin");
                std::fs::write(&path,&bytes).unwrap();
                b=Kernel::decode(&std::fs::read(path).unwrap()).unwrap();
                assert_eq!(b.encode(),bytes);
                assert_eq!(b.event_bytes().unwrap(),events);
                let mut bad=bytes.clone();bad[0]^=1;assert!(Kernel::decode(&bad).is_err());
                assert!(Kernel::decode(&bytes[..bytes.len()-1]).is_err());
                let mut bad=bytes.clone();bad.push(0);assert!(Kernel::decode(&bad).is_err());
                let mut bad=bytes.clone();let last=bad.len()-1;bad[last]^=1;assert!(Kernel::decode(&bad).is_err());
            }
        }
        assert!(a.invariant());assert!(b.invariant());let bytes=a.encode();assert_eq!(bytes,b.encode());
        let events=a.event_bytes().unwrap();assert_eq!(events,b.event_bytes().unwrap());
        assert_eq!(a.events().unwrap().len(),a.counts().0);
        std::fs::write(std::path::Path::new(&dir).join(format!("events-{seed:03}.bin")),events).unwrap();
        assert_eq!(a.engine(),b.engine());a.engine().world().invariant();
        let(n,rejected,c,p)=a.counts();
        executed+=n;refused+=rejected;cancelled+=c;pending+=p;
        println!("CASE\t{}\t{}\t{}\t{}\t{}\t{}",seed,n,rejected,c,p,bytes.len());
        std::fs::write(std::path::Path::new(&dir).join(format!("state-{seed:03}.bin")),bytes).unwrap();
    }
    println!("RD01G_PASS\t30\t90\t360\t{}\t{}\t{}\t{}",executed,refused,cancelled,pending);
}
