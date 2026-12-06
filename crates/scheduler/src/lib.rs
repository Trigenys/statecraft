//! Deterministic deadline queue; payloads are owned by the caller.
use std::cmp::Reverse;
use std::collections::BinaryHeap;
#[derive(Clone,Default)]
pub struct Scheduler { heap:BinaryHeap<Reverse<(u32,u64)>> }
impl Scheduler {
    pub fn push(&mut self,due:u32,id:u64){self.heap.push(Reverse((due,id)));}
    pub fn pop_due(&mut self,tick:u32)->Option<u64>{
        if self.heap.peek()?.0.0>tick{return None}
        self.heap.pop().map(|Reverse((_,id))|id)
    }
}
#[cfg(test)] mod tests { use super::*; #[test] fn ties_and_deadlines(){let mut q=Scheduler::default();q.push(5,8);q.push(3,9);q.push(5,2);assert_eq!(q.pop_due(2),None);assert_eq!(q.pop_due(3),Some(9));assert_eq!(q.pop_due(5),Some(2));assert_eq!(q.pop_due(5),Some(8));assert_eq!(q.pop_due(5),None);} }
