import assert from 'node:assert/strict';
import {writeFileSync} from 'node:fs';
import {calendar,dueEscalation,type Pack} from './director.ts';
const pack:Pack={id:'fiction',version:'1',firstMin:2,firstMax:5,lastTurn:24,minCount:4,maxCount:7,archetypes:[
{id:'energy',realm:'MO',kind:'PublishCrisis',version:'1',duration:3},
{id:'flood',realm:'MO',kind:'PublishCrisis',version:'1',duration:4},
{id:'health',realm:'MO',kind:'PublishCrisis',version:'1',duration:2}]};
const variants=new Set<string>();
for(let seed=0;seed<256;seed++){
  const result=calendar(seed,pack);
  assert.deepEqual(result,calendar(seed,{...pack,archetypes:[...pack.archetypes].reverse()}));
  assert.equal(result.shortfall,0);
  assert.equal(result.entries.length,result.targetCount);
  const ticks=result.entries.map(x=>x.tick);
  assert.equal(new Set(ticks).size,ticks.length);
  assert(ticks.every(t=>t>=pack.firstMin && t<=pack.lastTurn));
  assert(ticks.every(t=>!(ticks.includes(t+1)&&ticks.includes(t+2))));
  assert(result.entries.every(e=>e.deadline>e.tick));
  variants.add(JSON.stringify(ticks));
}
assert(variants.size>100);
assert.throws(()=>calendar(1.5,pack));
assert.throws(()=>calendar(1,{...pack,archetypes:[]}));
assert.throws(()=>calendar(1,{...pack,archetypes:[pack.archetypes[0],pack.archetypes[0]]}));
assert(!dueEscalation(5,5,false));
assert(dueEscalation(6,5,false));
assert(!dueEscalation(6,5,true));
const dense=calendar(1,{...pack,firstMin:1,firstMax:1,lastTurn:3,minCount:3,maxCount:3});
assert.equal(dense.shortfall,1);
const result=calendar(42,pack);
writeFileSync(process.argv[2],JSON.stringify({pack,result}));
console.log('GOVSIM_CALENDAR_OK 256 seeds');
