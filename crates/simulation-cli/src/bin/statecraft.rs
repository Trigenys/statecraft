//! First interactive political sandbox. All roles are playable for tutorial purposes.
use std::{io::{self,BufRead,Write},path::PathBuf};
use simulation_core::Kernel;
use institution_engine::{Command,Person};
const HELP:&str="help | status | roles | propose ACTOR BILL AMOUNT | vote ACTOR BILL yes/no | enact ACTOR BILL | appoint ACTOR PERSON | spend ACTOR BILL AMOUNT | schedule ACTOR BILL AMOUNT DELAY | advance DAYS | timeline | save | load | quit";
fn status(k:&Kernel){
    let w=k.engine().world();let (n,rejected,cancelled,pending)=k.counts();
    println!("STATE day={} version={} treasury={} services={} requests={} rejected={} cancelled={} pending={}",k.current_tick(),w.version,w.treasury,w.service,n,rejected,cancelled,pending);
    for (id,b) in &w.bills{println!("BILL {id} ceiling={} spent={} enacted={} yes={} no={}",b.amount,b.spent,b.enacted,b.votes.values().filter(|x|**x).count(),b.votes.values().filter(|x|!**x).count());}
}
fn parse<T:std::str::FromStr>(s:&str)->Result<T,String>{s.parse().map_err(|_|format!("invalid number: {s}"))}
fn run(k:&mut Kernel,root:&std::path::Path,line:&str)->Result<bool,String>{
    let p:Vec<_>=line.split_whitespace().collect();
    let command=match p.as_slice(){
        []=>return Ok(true),
        ["help"]=>{println!("{HELP}");return Ok(true)},
        ["status"]=>{status(k);return Ok(true)},
        ["roles"]=>{for (id,r) in &k.engine().world().roles{println!("ROLE {} {:?}",id.0,r)}return Ok(true)},
        ["timeline"]=>{for e in k.events().map_err(str::to_owned)?.iter().rev().take(20).rev(){println!("EVENT {} command={} actor={} version={} {:?}",e.sequence,e.command_id,e.actor.0,e.world_version,e.event);}return Ok(true)},
        ["advance",days]=>{k.advance_days(parse(days)?)?;status(k);return Ok(true)},
        ["schedule",actor,bill,amount,delay]=>{let id=k.schedule_player(parse(actor)?,Command::Transfer{bill:parse(bill)?,amount:parse(amount)?},parse(delay)?)?;println!("SCHEDULED {id}");return Ok(true)},
        ["save"]=>{let g=persistence::save(root,&k.encode()).map_err(|e|e.to_string())?;println!("SAVED {g}");return Ok(true)},
        ["load"]=>{let(g,restored)=persistence::load(root,|b|Kernel::decode(b).ok()).map_err(|e|e.to_string())?;*k=restored;println!("LOADED {g}");status(k);return Ok(true)},
        ["quit"]=>return Ok(false),
        ["propose",a,b,v]=>(parse(a)?,Command::Propose{bill:parse(b)?,amount:parse(v)?}),
        ["vote",a,b,v]=>(parse(a)?,Command::Vote{bill:parse(b)?,yes:match *v{"yes"=>true,"no"=>false,_=>return Err("vote yes/no".into())}}),
        ["enact",a,b]=>(parse(a)?,Command::Enact{bill:parse(b)?}),
        ["appoint",a,p]=>(parse(a)?,Command::Appoint{person:Person(parse(p)?)}),
        ["spend",a,b,v]=>(parse(a)?,Command::Transfer{bill:parse(b)?,amount:parse(v)?}),
        _=>return Err("unknown command or arity; help".into())
    };
    println!("RECEIPT {:?}",k.player_command(command.0,command.1)?);Ok(true)
}
fn main()->Result<(),Box<dyn std::error::Error>>{
    let args:Vec<_>=std::env::args_os().skip(1).collect();
    if args.is_empty()||args.len()>2{return Err("usage: statecraft SAVE_DIRECTORY [--resume]".into())}
    let root=PathBuf::from(&args[0]);
    let mut k=if args.get(1).is_some_and(|x|x=="--resume"){
        let(g,k)=persistence::load(&root,|b|Kernel::decode(b).ok())?;println!("LOADED {g}");k
    }else{
        if args.len()!=1||persistence::has_history(&root)?{return Err("existing history: use --resume or new directory".into())}
        Kernel::new(42)
    };
    println!("STATECRAFT — Republic of Asteria / political sandbox");println!("Tutorial: control any of five officials; no autonomous agents yet. {HELP}");status(&k);
    for line in io::stdin().lock().lines(){match run(&mut k,&root,&line?){Ok(false)=>break,Ok(true)=>{},Err(e)=>println!("ERROR {e}")};io::stdout().flush()?;}
    Ok(())
}
