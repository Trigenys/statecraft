import * as d from "../p06-lab03/rules.mjs";
import fs from "node:fs";
import assert from "node:assert/strict";
function qualifyComplete(d){
 const eq=(x,y)=>JSON.stringify(x)===JSON.stringify(y),assert=(v,m)=>{if(!v)throw Error(m)};
 const actors=["amina","marc","estelle","noor"],names=["repair","respond","defer"],train=Array.from({length:16},(_,i)=>i),hold=[42,99,2026,9999,4294967295,17,29,53],types=d.ARCHETYPES;
 function play(seed,type,policy,config,measure=false){
  let s=d.tick(d.start(seed,"reference","ocean-v4",type,config)),saved=0,freedom=0;
  while(!s.ended){const a=d.options(s),c=JSON.parse(JSON.stringify(s));for(const p of Object.values(c.profiles)){p.values.publicService=5;p.values.proceduralIntegrity=95;for(const k of d.OCEAN)p.traits[k]=95;}assert(eq(a,d.options(c)),"freedom");freedom++;
   if(measure){assert(eq(s,d.decodeSave(d.encodeSave(s))),"save roundtrip");saved++;}
   const action=a.length===1?a[0]:policy==="repair"&&a.includes("repair")?"repair":policy==="defer"?"defer":"respond",stance=policy==="repair"?"service+":policy==="defer"?"procedure-":"unchanged";
   s=d.act(s,action,stance);if(measure){assert(eq(s,d.decodeSave(d.encodeSave(s))),"closed save roundtrip");saved++;}if(!s.ended)s=d.tick(s);
  }
  assert(s.choices.length===12&&s.budget+s.committed===6,"terminal");assert(s.profiles.player.values.publicService===(policy==="repair"?82:70)&&s.profiles.player.values.proceduralIntegrity===(policy==="defer"?58:70),"player values explicit");
  const nodes=new Map(s.causalNodes.map((n,i)=>[n.id,i]));assert(s.causalEdges.every(e=>nodes.has(e.from)&&nodes.has(e.to)&&nodes.get(e.from)<nodes.get(e.to)),"DAG");
  const ds=s.causalNodes.filter(n=>n.kind==="npc-deliberation");assert(ds.length===48,"one agenda per actor/month");for(const n of ds){assert(n.chosen===null||n.eligible.includes(n.chosen),"ineligible choice");assert(n.scores.some(v=>v.kind===null),"no-op absent");}
  return {s,saved,freedom,ds};
 }
 function batch(seeds,config,measure){let runs=0,wait=0,decisions=0,scenes=0,quiet=0,repair=0,save=0,freedom=0,npcChanged=0,distinct=new Set(),byActor=Object.fromEntries(actors.map(a=>[a,{wait:0,act:0,kinds:{}}]));
  for(const seed of seeds)for(const policy of names){const type=types[seed%16];const x=play(seed,type,policy,config,measure);const {s,ds}=x;if(measure)assert(eq(s,play(seed,type,policy,config,false).s),"replay");runs++;save+=x.saved;freedom+=x.freedom;for(const n of ds){decisions++;const a=byActor[n.actor];if(n.chosen===null){wait++;a.wait++;}else{a.act++;a.kinds[n.chosen]=(a.kinds[n.chosen]||0)+1;}}scenes+=s.events.filter(e=>e.type==="scene").length;quiet+=s.events.filter(e=>e.type==="quiet").length;repair+=s.causalNodes.filter(e=>e.kind==="repair-delivered").length;npcChanged+=actors.filter(id=>Object.values(s.profiles[id].values).some(v=>v!==70)).length;distinct.add(JSON.stringify(s.events.filter(e=>e.type==="scene")));}
  return {runs,decisions,wait,scenes,quiet,repair,save,freedom,npcChanged,distinct:distinct.size,byActor};
 }
 const candidates={};for(const config of Object.keys(d.CONFIGS))candidates[config]=batch(train,config,false);
 // Candidate selection: prioritize 20–50% discretionary wait, 5–35% quiet months, meaningful opportunities for every actor.
 function loss(x){const w=x.wait/x.decisions,q=x.quiet/(x.runs*12);return Math.abs(w-.40)+Math.abs(q-.20)+Object.values(x.byActor).filter(a=>!a.act||!a.wait).length+(x.repair===0?1:0);}
 const ranking=Object.keys(candidates).sort((a,b)=>loss(candidates[a])-loss(candidates[b])||a.localeCompare(b));const selected=ranking[0];
 const holdout=batch(hold,selected,true);const allTypes=batch(types.map((_,i)=>i+1000),selected,true);
 let s=d.tick(d.start(42,"reference","ocean-v4","INTJ",selected));let rejected=0;const good=JSON.parse(d.encodeSave(s));for(const bad of [{...good,version:99},{...good,rule:"wrong"},{...good,configuration:"invalid"},{...good,phase:"ENDED"},{...good,commands:[{month:1,scene:"bogus",action:"wait",stance:"unchanged"}]}]){try{d.decodeSave(JSON.stringify(bad));throw Error("accepted bad save");}catch(e){if(e.message==="accepted bad save")throw e;rejected++;}}
 return {candidates,losses:Object.fromEntries(ranking.map(k=>[k,loss(candidates[k])])),selected,holdout,allTypes,rejected,limits:"Synthetic design target, not human balancing. NPC utility covers role-bound initiatives, not all actions; convictions are two fictional priority weights, not political identity. Command replay saves version 1 only, no production DB. Browser and CI require independent execution."};
}
const report=qualifyComplete(d);assert.deepEqual(report,JSON.parse(fs.readFileSync(new URL("./complete-report.json",import.meta.url),"utf8")));console.log(JSON.stringify(report,null,2));
