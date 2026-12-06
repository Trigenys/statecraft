//! Single-writer immutable checkpoint generations; not SQLite or power-loss qualification.
use std::{fs,io::{self,Read,Write},path::Path};
const MAGIC:&[u8;8]=b"SCP00001";
const MAX:usize=4*1024*1024;
fn err(s:&str)->io::Error{io::Error::new(io::ErrorKind::InvalidData,s)}
// Accidental corruption detection only; not authentication.
fn checksum(b:&[u8])->u64{b.iter().fold(0xcbf29ce484222325u64,|h,x|(h^u64::from(*x)).wrapping_mul(0x100000001b3))}
fn generation(name:&str)->Option<u64>{
    let s=name.strip_prefix("save-")?;
    let s=s.strip_suffix(".bin").or_else(||s.strip_suffix(".tmp"))?;
    if s.len()!=20||!s.bytes().all(|b|b.is_ascii_digit()){return None}
    s.parse().ok()
}
fn generations(root:&Path)->io::Result<Vec<(u64,bool)>>{
    let mut v=Vec::new();
    if !root.exists(){return Ok(v)}
    for entry in fs::read_dir(root)?{
        let e=entry?;let n=e.file_name();let n=n.to_string_lossy();
        if let Some(g)=generation(&n){v.push((g,n.ends_with(".bin")))}
    }
    Ok(v)
}
pub fn has_history(root:&Path)->io::Result<bool>{Ok(!generations(root)?.is_empty())}
fn envelope(g:u64,payload:&[u8])->Vec<u8>{
    let mut b=MAGIC.to_vec();b.extend(g.to_le_bytes());b.extend((payload.len() as u64).to_le_bytes());b.extend(payload);
    b.extend(checksum(&b).to_le_bytes());b
}
fn decode(b:&[u8],g:u64)->io::Result<&[u8]>{
    if b.len()<32||b.len()>MAX+32||!b.starts_with(MAGIC){return Err(err("header"))}
    if u64::from_le_bytes(b[8..16].try_into().unwrap())!=g{return Err(err("generation"))}
    let n=u64::from_le_bytes(b[16..24].try_into().unwrap());
    if n>MAX as u64||n as usize+32!=b.len(){return Err(err("length"))}
    if checksum(&b[..b.len()-8])!=u64::from_le_bytes(b[b.len()-8..].try_into().unwrap()){return Err(err("checksum"))}
    Ok(&b[24..b.len()-8])
}
pub fn save(root:&Path,payload:&[u8])->io::Result<u64>{
    if payload.len()>MAX{return Err(err("payload limit"))}
    fs::create_dir_all(root)?;
    let g=generations(root)?.iter().map(|x|x.0).max().unwrap_or(0).checked_add(1).ok_or_else(||err("generation overflow"))?;
    let temp=root.join(format!("save-{g:020}.tmp"));let final_path=root.join(format!("save-{g:020}.bin"));
    let mut file=fs::OpenOptions::new().write(true).create_new(true).open(&temp)?;
    file.write_all(&envelope(g,payload))?;file.sync_all()?;drop(file);
    // Single writer only; final name is new. Old generations remain intact.
    fs::rename(&temp,&final_path)?;
    #[cfg(unix)] fs::File::open(root)?.sync_all()?;
    Ok(g)
}
pub fn load<T>(root:&Path,validate:impl Fn(&[u8])->Option<T>)->io::Result<(u64,T)>{
    let mut gs=generations(root)?;gs.sort_unstable_by(|a,b|b.0.cmp(&a.0));
    for (g,committed) in gs{
        if !committed{continue}
        let p=root.join(format!("save-{g:020}.bin"));
        let mut b=Vec::new();
        if fs::File::open(p).and_then(|f|f.take((MAX+33) as u64).read_to_end(&mut b)).is_err(){continue}
        if let Ok(payload)=decode(&b,g){if let Some(value)=validate(payload){return Ok((g,value))}}
    }
    Err(err("no valid committed checkpoint"))
}
#[cfg(test)]
mod tests{
    use super::*;
    #[test] fn envelope_detects_changes(){
        let mut b=envelope(1,b"test");assert_eq!(decode(&b,1).unwrap(),b"test");assert!(decode(&b,2).is_err());b[24]^=1;assert!(decode(&b,1).is_err());
    }
}
