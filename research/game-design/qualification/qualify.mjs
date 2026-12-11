import fs from "node:fs";
import assert from "node:assert/strict";
import * as b from "../p06-lab02/rules.mjs";
import * as d from "../p06-lab03/rules.mjs";
const read=p=>fs.readFileSync(new URL(p,import.meta.url),"utf8");
const src1=read("../p06-lab01/index.html").split("<script>")[1].split('let s=init(),mode=')[0];
const a=new Function(src1+"\nreturn {init,step};")();
const embedded={lab2:read("../p06-lab02/index.html").includes(read("../p06-lab02/rules.mjs").replace(/\nexport \{[^}]+\};\n?$/,"")),lab3:read("../p06-lab03/index.html").includes(read("../p06-lab03/rules.mjs").replace(/\nexport \{[^}]+\};\n?$/,""))};
function qualify(a,b,d,embedded){
 const eq=(x,y)=>JSON.stringify(x)===JSON.stringify(y),check=(v,msg)=>{if(!v)throw Error(msg)};
 const seeds=[...Array.from({length:60},(_,i)=>i),99,2026,9999,4294967295];
 const histories=[];let passed=0,rejected=0,transfers=0,lab2Runs=0,lab2Replay=0;
 const lab1Outcomes=new Set(),lab2Outcomes=new Set();
 for(const x of ["amina","marc","estelle","self"])for(const y of ["full","phased","postpone"]){
  const s=a.step(a.step(a.init(),x),y);
  for(const z of s.passed?["inspect","listen","wait"]:["repair","reconsult","wait"]){
   const t=a.step(s,z);histories.push([x,y,z]);if(t.passed)passed++;else rejected++;
   check(t.turn===3&&t.budget+t.spent===6,"lab1 invariant");lab1Outcomes.add(JSON.stringify([t.passed,t.budget,t.service,t.trust]));
   for(const seed of seeds){const u=b.initial([x,y,z],seed);check(["budget","spent","service","trust"].every(k=>u[k]===t[k])&&u.adopted===t.passed,"lab1->2 projection drift");transfers++;
    const walk=(state,actions)=>{if(state.stage===3){lab2Runs++;check(state.pending.length===0&&state.budget+state.spent===6,"lab2 terminal");let replay=b.initial([x,y,z],seed);for(const action of actions)replay=b.advance(replay,action);check(eq(state,replay),"lab2 replay");lab2Replay++;lab2Outcomes.add(JSON.stringify(state.endorsement));return;}for(const action of b.options(state))walk(b.advance(state,action),[...actions,action]);};walk(u,[]);
   }
  }
 }
 const policies={respond:(s,r)=>"respond",delegate:(s,r)=>"delegate",defer:(s,r)=>"defer",decline:(s,r)=>"decline",adaptive:(s,r)=>r.urgency>=4?"respond":r.actor==="marc"?"delegate":s.month%2?"defer":"respond",alternating:(s,r)=>["respond","delegate","defer","decline"][(s.month-1)%4]};
 const orders=new Set(),worlds=new Set();let runs=0,replayMatches=0,months=0,scenes=0,quiet=0,initiatives=0,expires=0,policyDivergence=0,historyDivergence=0,sceneProvenance=0,cooldownChecks=0,invalidRejected=0;const actions={},policyStats={};
 function play(seed,prior,policy,measure){
  let s=d.start(seed,prior);let order=[],last={};for(let month=1;month<=12;month++){
   s=d.tick(s);const rr=s.requests.find(x=>x.id===s.scene);
   check(s.month===month,"month sequence");
   if(rr){check(rr.created<=month&&rr.expires>month,"expired scene");check(last[rr.actor]===undefined||month-last[rr.actor]>=2,"cooldown");last[rr.actor]=month;check(s.events.some(e=>e.type==="initiative"&&e.actor===rr.actor&&e.detail===rr.kind&&e.month===rr.created),"scene provenance");order.push(rr.actor+":"+rr.kind);if(measure){scenes++;sceneProvenance++;cooldownChecks++;}}
   else{order.push("-");if(measure)quiet++;}
   if(measure){try{d.act(s,"invalid");throw Error("accepted forbidden")}catch(e){check(e.message==="invalid action","invalid rejection");invalidRejected++;}}
   const action=rr?policies[policy](s,rr):"wait";if(measure)actions[action]=(actions[action]||0)+1;
   s=d.act(s,action);check(s.budget+s.committed===6&&s.service>=0,"lab3 resources");
  }
  check(s.ended&&s.month===12&&s.choices.length===12,"lab3 terminal");return {s,order,world:s.events.filter(e=>e.type==="world")};
 }
 for(const seed of seeds){
  const byPrior={};for(const prior of ["reference","dialogue"]){byPrior[prior]={};for(const policy of Object.keys(policies)){
   const x=play(seed,prior,policy,true),y=play(seed,prior,policy,false);check(eq(x,y),"lab3 replay mismatch");runs++;replayMatches++;months+=12;orders.add(x.order.join("|"));worlds.add(JSON.stringify(x.world));initiatives+=x.s.events.filter(e=>e.type==="initiative").length;expires+=x.s.events.filter(e=>e.type==="expired").length;
   byPrior[prior][policy]=x;const p=policyStats[policy]??={runs:0,scenes:0,quiet:0,serviceSum:0};p.runs++;p.scenes+=x.order.filter(o=>o!=="-").length;p.quiet+=x.order.filter(o=>o==="-").length;p.serviceSum+=x.s.service;
  }const values=Object.values(byPrior[prior]);check(values.every(x=>eq(x.world,values[0].world)),"policy changed external incidents");if(new Set(values.map(x=>x.order.join("|"))).size>1)policyDivergence++;}
  check(eq(byPrior.reference.respond.world,byPrior.dialogue.respond.world),"prior changed external incidents");if(byPrior.reference.respond.order.join("|")!==byPrior.dialogue.respond.order.join("|"))historyDivergence++;
 }
 const probes=[];function probe(id,fn,expectation){try{fn();probes.push({id,result:"ACCEPTED",expectation});}catch(e){probes.push({id,result:"REJECTED",reason:e.message,expectation});}}
 const s=d.tick(d.start(42));const after=d.act(s,d.options(s)[0]);probe("duplicate-action-same-month",()=>d.act(after,"wait"),"REJECTED");
 let qs=null;for(const seed of seeds){let z=d.start(seed);for(let i=0;i<12;i++){z=d.tick(z);if(!z.scene&&z.month<12){qs=z;break;}z=d.act(z,d.options(z)[0]);}if(qs)break;}
 check(qs,"no quiet fixture");probe("skip-quiet-month-action",()=>d.tick(qs),"REJECTED");
 probe("tick-with-pending-scene",()=>d.tick(s),"REJECTED");probe("action-before-first-tick",()=>d.act(d.start(),"wait"),"REJECTED");
 const test=play(42,"reference","respond",false).s;probe("tick-after-terminal",()=>d.tick(test),"REJECTED");probe("action-after-terminal",()=>d.act(test,"wait"),"REJECTED");
 const fixedWorld=Object.values(policyStats).map(p=>p.serviceSum);check(fixedWorld.every(v=>v===fixedWorld[0]),"unexpected service policy difference");
 return {source:"P06-LAB01/02/03 exact rules",seeds:seeds.length,embeddedSourceChecks:embedded,lab1:{histories:histories.length,adopted:passed,notAdopted:rejected,distinctOutcomeTuples:lab1Outcomes.size},lab2:{projectionComparisons:transfers,terminalRuns:lab2Runs,replayMatches:lab2Replay,distinctNpcResponses:lab2Outcomes.size},lab3:{runs,replayMatches,months,scenes,quiet,initiatives,expires,distinctSceneOrders:orders.size,distinctExternalTraces:worlds.size,policyDivergencePairs:policyDivergence,policyDivergenceDenominator:seeds.length*2,historyDivergenceSeeds:historyDivergence,sceneProvenance,cooldownChecks,invalidRejected,actions,policyStats},phaseProbes:probes,limitations:["No browser/mobile or human playtest","LAB03 is partial handoff fixture, not general LAB02 import","Policies differ in narrative trajectory but not physical service in LAB03; budget fixed, no meaningful resource tradeoff in this lab","No calibrated political or economic model","Phase probes now pass; experimental mode measured separately."]};
}
const report=qualify(a,b,d,embedded);assert.deepEqual(report,JSON.parse(read("./report.json")));console.log(JSON.stringify(report,null,2));
