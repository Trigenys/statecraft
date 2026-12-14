//! CLI test bridge. Prefix token protocol is NOT the canonical application wire format.
use statecraft_native_lab::{Value,Result,wire,Phase,ScheduleKey,ordered};
use std::collections::BTreeMap;
use std::io::{self,Read};
use std::time::Instant;

fn hex(s:&str)->Result<String>{
    if s.len()%2!=0{return Err("bad hex");}
    let bytes=s.as_bytes().chunks_exact(2).map(|p|{
        let a=(p[0] as char).to_digit(16).ok_or("bad hex")?;
        let b=(p[1] as char).to_digit(16).ok_or("bad hex")?;
        Ok((a*16+b) as u8)
    }).collect::<Result<Vec<_>>>()?;
    String::from_utf8(bytes).map_err(|_|"bad utf8")
}
fn parse<'a>(it:&mut impl Iterator<Item=&'a str>,depth:usize)->Result<Value>{
    if depth>16{return Err("depth");}
    let token=it.next().ok_or("missing token")?;
    let (tag,data)=token.split_at(1);
    match tag {
        "n" if data.is_empty()=>Ok(Value::Null),
        "b" if data=="0"||data=="1"=>Ok(Value::Bool(data=="1")),
        "i"=>Ok(Value::Int(data.parse().map_err(|_|"bad int")?)),
        "s"=>Ok(Value::Str(hex(data)?)),
        "a"|"o"=>{
            let count:usize=data.parse().map_err(|_|"bad count")?;
            if count>256{return Err("count limit");}
            if tag=="a" {Ok(Value::Array((0..count).map(|_|parse(it,depth+1)).collect::<Result<Vec<_>>>()?))}
            else{
                let mut m=BTreeMap::new();
                for _ in 0..count {
                    let k=match parse(it,depth+1)?{Value::Str(s)=>s,_=>return Err("bad key")};
                    let v=parse(it,depth+1)?;
                    if m.insert(k,v).is_some(){return Err("duplicate key");}
                }
                Ok(Value::Object(m))
            }
        },
        _=>Err("bad token"),
    }
}
fn run(line:&str)->Result<String>{
    let mut it=line.split_ascii_whitespace();
    match it.next().ok_or("missing op")?{
        "wire"=>{
            let v=parse(&mut it,0)?;
            if it.next().is_some(){return Err("trailing data");}
            wire(&v)
        },
        "order"=>{
            let n:usize=it.next().ok_or("missing count")?.parse().map_err(|_|"bad count")?;
            if n>100000{return Err("too many keys");}
            let mut keys=Vec::with_capacity(n);
            for _ in 0..n{
                let tick=it.next().ok_or("tick")?.parse().map_err(|_|"tick")?;
                let phase=Phase::parse(it.next().ok_or("phase")?)?;
                let priority=it.next().ok_or("priority")?.parse().map_err(|_|"priority")?;
                let seq=it.next().ok_or("seq")?.parse().map_err(|_|"seq")?;
                let id=hex(it.next().ok_or("id")?)?;
                keys.push(ScheduleKey::new(tick,phase,priority,seq,id)?);
            }
            if it.next().is_some(){return Err("trailing data");}
            Ok(ordered(keys)?.iter().map(|k|k.id()).collect::<Vec<_>>().join(","))
        },
        _=>Err("unknown op")
    }
}
fn main(){
    let mut input=String::new();
    io::stdin().read_to_string(&mut input).expect("stdin");
    let start=Instant::now();
    for line in input.lines(){
        match run(line){Ok(v)=>println!("OK\t{v}"),Err(_)=>println!("ERR")}
    }
    eprintln!("native_elapsed_us={}",start.elapsed().as_micros());
}
