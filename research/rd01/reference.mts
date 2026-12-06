// Independent experimental reference, not a dependency on Lutter.
import { createHash } from "node:crypto";
import assert from "node:assert/strict";
type Event = { at: number; id: number; from: number; to: number; amount: number };
type State = { now: number; nextId: number; rng: number[]; balances: number[]; queue: Event[] };
const U32 = 0x100000000;
function draw(s: State, stream: number): number {
  // Numerical Recipes LCG: intentionally simple, portable reference, not a final PRNG.
  s.rng[stream] = (Math.imul(s.rng[stream]!, 1664525) + 1013904223) >>> 0;
  return s.rng[stream]!;
}
function bounded(s: State, stream: number, n: number): number {
  if (!Number.isInteger(n) || n < 1 || n > U32) throw Error("invalid bound");
  const limit = U32 - U32 % n;
  let v: number;
  do { v = draw(s, stream); } while (v >= limit);
  return v % n;
}
function makeState(seed: number, n: number): State {
  if (!Number.isInteger(n) || n < 2 || n > 100000) throw Error("invalid entity count");
  return { now: 0, nextId: 1, rng: [seed >>> 0, (seed ^ 0x9e3779b9) >>> 0],
    balances: Array(n).fill(1000), queue: [] };
}
function schedule(s: State, at: number, from: number, to: number, amount: number): number {
  if (!Number.isSafeInteger(at) || at < s.now || !Number.isInteger(from) || !Number.isInteger(to)
    || from < 0 || from >= s.balances.length || to < 0 || to >= s.balances.length
    || from === to || !Number.isSafeInteger(amount) || amount <= 0
    || s.nextId >= Number.MAX_SAFE_INTEGER) throw Error("invalid event");
  const id = s.nextId++;
  s.queue.push({ at, id, from, to, amount });
  return id;
}
function cancel(s: State, id: number): boolean {
  const pos = s.queue.findIndex(e => e.id === id);
  if (pos < 0) return false;
  s.queue.splice(pos, 1); return true;
}
function advance(s: State, target: number): void {
  if (!Number.isSafeInteger(target) || target < s.now) throw Error("invalid clock");
  s.queue.sort((a,b) => a.at-b.at || a.id-b.id);
  let i=0;
  for (; i<s.queue.length && s.queue[i]!.at<=target; i++) {
    const e=s.queue[i]!;
    if (s.balances[e.from]! >= e.amount) {
      s.balances[e.from]! -= e.amount; s.balances[e.to]! += e.amount;
    }
  }
  s.queue.splice(0,i); s.now=target;
}
function canonical(s: State): string {
  const q=[...s.queue].sort((a,b)=>a.at-b.at || a.id-b.id);
  return [s.now,s.nextId,s.rng.join(","),s.balances.join(","),q.map(e=>[e.at,e.id,e.from,e.to,e.amount].join(",")).join(";")].join("|");
}
function experiment(seed: number,n: number,months: number,restore: boolean): State {
  let s=makeState(seed,n);
  for(let m=1;m<=months;m++){
    const at=m*30;
    for(let i=0;i<32;i++){
      const from=bounded(s,0,n), offset=1+bounded(s,0,n-1), to=(from+offset)%n;
      const due=at+bounded(s,1,61), amount=1+bounded(s,1,100);
      const id=schedule(s,due,from,to,amount);
      if(i%11===0) assert(cancel(s,id));
    }
    advance(s,at);
    if(restore && m===Math.floor(months/2)) s=JSON.parse(JSON.stringify(s)) as State;
  }
  advance(s,months*30+60);
  assert.equal(s.queue.length,0);
  assert.equal(s.balances.reduce((a,b)=>a+b,0),n*1000);
  assert(s.balances.every(x=>Number.isSafeInteger(x)&&x>=0));
  return s;
}
function checks(){
  const s=makeState(1,3);
  assert.deepEqual([draw(s,0),draw(s,0),draw(s,0)],[1015568748,1586005467,2165703038]);
  const a=makeState(7,3), b=makeState(7,3); draw(a,1); assert.equal(draw(a,0),draw(b,0));
  a.balances=[10,0,0]; schedule(a,1,0,1,10); schedule(a,1,0,2,10); advance(a,1);
  assert.deepEqual(a.balances,[0,10,0]); assert.throws(()=>schedule(a,0,0,1,1));
  assert.throws(()=>bounded(a,0,0)); assert.throws(()=>schedule(a,2,0,0,1));
  const id=schedule(a,2,1,2,5); assert(cancel(a,id)); assert(!cancel(a,id)); advance(a,2);
  assert.deepEqual(a.balances,[0,10,0]);
}
checks();
for(const [n,months,seeds] of [[1000,120,100],[10000,360,10],[100000,1200,3]]){
  for(let seed=1;seed<=seeds!;seed++){
    const a=experiment(seed,n!,months!,false), b=experiment(seed,n!,months!,true);
    assert.equal(canonical(a),canonical(b));
    const hash=createHash("sha256").update(canonical(a)).digest("hex");
    console.log([n,months,seed,hash].join("\t"));
  }
}
