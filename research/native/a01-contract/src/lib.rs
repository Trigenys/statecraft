//! A01 research-only native wire and ordering contract. No production runtime.
use std::collections::BTreeMap;
pub const PROFILE: &str = "statecraft-ascii-int64-v1";
pub type Result<T> = std::result::Result<T, &'static str>;
#[derive(Clone, Debug, PartialEq, Eq)]
pub enum Value {
    Null, Bool(bool), Int(i64), Str(String), Array(Vec<Value>), Object(BTreeMap<String, Value>),
}
fn string(s: &str, out: &mut String) -> Result<()> {
    if s.len() > 4096 || !s.bytes().all(|b| (32..=126).contains(&b)) {
        return Err("wire ASCII string");
    }
    out.push('"');
    for c in s.chars() {
        if c == '"' || c == '\\' { out.push('\\'); }
        out.push(c);
    }
    out.push('"');
    Ok(())
}
fn encode(v: &Value, depth: usize, out: &mut String) -> Result<()> {
    if depth > 16 { return Err("wire nesting limit"); }
    match v {
        Value::Null => out.push_str("null"),
        Value::Bool(v) => out.push_str(if *v {"true"} else {"false"}),
        Value::Int(v) => out.push_str(&v.to_string()),
        Value::Str(v) => string(v, out)?,
        Value::Array(values) => {
            if values.len() > 256 { return Err("wire array limit"); }
            out.push('[');
            for (i,v) in values.iter().enumerate() {
                if i > 0 {out.push(',');}
                encode(v, depth+1, out)?;
            }
            out.push(']');
        }
        Value::Object(values) => {
            if values.len() > 256 { return Err("wire object limit"); }
            out.push('{');
            for (i,(k,v)) in values.iter().enumerate() {
                if k.is_empty() || depth+1 > 16 { return Err("wire object keys"); }
                if i > 0 {out.push(',');}
                string(k,out)?;
                out.push(':');
                encode(v,depth+1,out)?;
            }
            out.push('}');
        }
    }
    if out.len() > 65536 { return Err("wire size limit"); }
    Ok(())
}
pub fn wire(v: &Value) -> Result<String> {
    let mut out=String::new();
    encode(v,0,&mut out)?;
    Ok(out)
}

#[derive(Clone, Copy, Debug, PartialEq, Eq, PartialOrd, Ord)]
pub enum Phase { DueAuthority, AutonomousIntent, OwnerExecution, PublicationObservation, NarrativeSelection }
impl Phase {
    pub fn parse(s: &str) -> Result<Self> {
        match s {
            "DUE_AUTHORITY"=>Ok(Self::DueAuthority),
            "AUTONOMOUS_INTENT"=>Ok(Self::AutonomousIntent),
            "OWNER_EXECUTION"=>Ok(Self::OwnerExecution),
            "PUBLICATION_OBSERVATION"=>Ok(Self::PublicationObservation),
            "NARRATIVE_SELECTION"=>Ok(Self::NarrativeSelection),
            _=>Err("invalid phase"),
        }
    }
}
#[derive(Clone, Debug, PartialEq, Eq, PartialOrd, Ord)]
pub struct ScheduleKey {
    tick:i64, phase:Phase, priority:i32, sequence:i64, id:String,
}
impl ScheduleKey {
    pub fn new(tick:i64, phase:Phase, priority:i32, sequence:i64, id:String)->Result<Self> {
        if tick<0 || sequence<=0 || id.is_empty() || id.len()>4096 || !id.bytes().all(|b|(32..=126).contains(&b)) {
            return Err("invalid schedule key");
        }
        Ok(Self{tick,phase,priority,sequence,id})
    }
    pub fn id(&self)->&str {&self.id}
}
pub fn ordered(mut keys:Vec<ScheduleKey>)->Result<Vec<ScheduleKey>> {
    let mut ids=std::collections::BTreeSet::new();
    let mut sequences=std::collections::BTreeSet::new();
    for k in &keys {
        if !ids.insert(k.id.clone()) || !sequences.insert(k.sequence) {return Err("duplicate schedule key");}
    }
    keys.sort();
    Ok(keys)
}
#[cfg(test)]
mod tests {
    use super::*;
    #[test] fn exact_wire() {
        let v=Value::Object(BTreeMap::from([("z".to_owned(),Value::Int(i64::MIN)),("a".to_owned(),Value::Str("a\\\"b".to_owned()))]));
        assert_eq!(wire(&v).unwrap(),r#"{"a":"a\\\"b","z":-9223372036854775808}"#);
    }
    #[test] fn rejects_non_ascii(){assert!(wire(&Value::Str("é".to_owned())).is_err());}
    #[test] fn phase_before_priority() {
        let a=ScheduleKey::new(1,Phase::OwnerExecution,i32::MAX,1,"a".to_owned()).unwrap();
        let b=ScheduleKey::new(1,Phase::PublicationObservation,i32::MIN,2,"b".to_owned()).unwrap();
        assert_eq!(ordered(vec![b,a]).unwrap()[0].id(),"a");
    }
}

pub mod portrait_age;
