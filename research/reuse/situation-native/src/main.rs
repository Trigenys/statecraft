use statig::blocking::*;
use std::io::{BufRead, BufReader};
#[derive(Default)]
struct Office;
enum Event { Vacancy, Appointment, Noise }
#[state_machine(initial = "State::active()", state(derive(Debug)))]
impl Office {
    #[state(superstate = "occupied")]
    fn active(event: &Event) -> Outcome<State> {
        match event { Event::Vacancy => Transition(State::vacant()), _ => Super }
    }
    #[superstate]
    fn occupied(event: &Event) -> Outcome<State> { let _ = event; Super }
    #[state(superstate = "continuity")]
    fn vacant(event: &Event) -> Outcome<State> {
        match event { Event::Appointment => Transition(State::interim()), _ => Super }
    }
    #[state(superstate = "continuity")]
    fn interim(event: &Event) -> Outcome<State> { let _ = event; Super }
    #[superstate]
    fn continuity(event: &Event) -> Outcome<State> { let _ = event; Super }
}
fn run(trace: &str) -> String {
    let mut machine = Office.state_machine();
    let mut out = Vec::new();
    for token in trace.bytes() {
        let event = match token { b'V' => Event::Vacancy, b'A' => Event::Appointment,
            b'N' => Event::Noise, _ => panic!("invalid event") };
        machine.handle(&event);
        let d = std::mem::discriminant(machine.state());
        let label = if d == std::mem::discriminant(&State::active()) { "office.occupied.active" }
            else if d == std::mem::discriminant(&State::vacant()) { "office.continuity.vacant" }
            else if d == std::mem::discriminant(&State::interim()) { "office.continuity.interim" }
            else { panic!("unexpected state") };
        out.push(label);
    }
    out.join(",")
}
fn main() {
    let path=std::env::args().nth(1).expect("fixture path");
    let file=std::fs::File::open(path).expect("fixture");
    let mut count=0;
    for line in BufReader::new(file).lines() {
        let line=line.expect("read trace");
        let (trace,expected)=line.split_once('\t').expect("TSV");
        assert_eq!(run(trace),expected,"trace {trace}");
        count+=1;
    }
    assert_eq!(count,1092);
    println!("STATECRAFT_STATIG_PARITY_OK {count}");
}
#[cfg(test)]
mod tests {
    use super::*;
    #[test] fn out_of_order() {
        assert_eq!(run("ANVA"),"office.occupied.active,office.occupied.active,office.continuity.vacant,office.continuity.interim");
    }
}
