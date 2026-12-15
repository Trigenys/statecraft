use statecraft_native_storage::*;
use std::path::Path;
fn main()->Result<(),Box<dyn std::error::Error>>{
    let path=std::env::args().nth(1).ok_or("database path required")?;
    let path=Path::new(&path);
    let mode=std::env::args().nth(2).ok_or("mode required")?;
    let mut db=open(path)?;
    match mode.as_str(){
        "prepare"=>{
            init(&mut db,"w")?;init(&mut db,"other")?;
            for (id,tick,priority,delta) in [("later",2,0,9),("second",1,0,3),("first",1,-1,7),("denied",1,1,-20)]{
                enqueue(&mut db,&Command{world:"w".into(),id:id.into(),tick,priority,delta})?;
            }
            enqueue(&mut db,&Command{world:"other".into(),id:"first".into(),tick:1,priority:0,delta:5})?;
            assert!(advance(&mut db,"w",2).is_err());
            advance(&mut db,"w",1)?;
            assert!(dispatch(&mut db,"w","second",false).is_err());
            assert!(dispatch(&mut db,"w","first",true).is_err());
            println!("{}",snapshot(&mut db,"w")?);
        },
        "resume"=>{
            let before=snapshot(&mut db,"w")?;
            db.execute("UPDATE queue SET delta=8 WHERE world='w' AND id='first'",[])?;
            assert!(dispatch(&mut db,"w","first",false).is_err());
            db.execute("UPDATE queue SET delta=7 WHERE world='w' AND id='first'",[])?;
            assert_eq!(snapshot(&mut db,"w")?,before);
            assert_eq!(dispatch(&mut db,"w","first",false)?,"APPLIED");
            assert_eq!(dispatch(&mut db,"w","first",false)?,"REPLAY");
            assert_eq!(dispatch(&mut db,"w","second",false)?,"APPLIED");
            assert_eq!(dispatch(&mut db,"w","denied",false)?,"REJECTED");
            assert_eq!(dispatch(&mut db,"w","denied",false)?,"REPLAY_REJECTED");
            advance(&mut db,"w",2)?;
            assert_eq!(dispatch(&mut db,"w","later",false)?,"APPLIED");
            advance(&mut db,"other",1)?;
            assert_eq!(dispatch(&mut db,"other","first",false)?,"APPLIED");
            println!("{}",snapshot(&mut db,"w")?);
            println!("{}",snapshot(&mut db,"other")?);
        },
        "verify"=>{
            assert_eq!(dispatch(&mut db,"w","first",false)?,"REPLAY");
            println!("{}",snapshot(&mut db,"w")?);
            println!("{}",snapshot(&mut db,"other")?);
            let integrity:String=db.query_row("PRAGMA integrity_check",[],|r|r.get(0))?;
            assert_eq!(integrity,"ok");
            let fk:i64=db.query_row("SELECT count(*) FROM pragma_foreign_key_check",[],|r|r.get(0))?;assert_eq!(fk,0);
        },
        _=>return Err("unknown mode".into())
    }
    eprintln!("sqlite={}",sqlite_version());
    Ok(())
}
