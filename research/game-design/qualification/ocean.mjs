import * as d from "../p06-lab03/rules.mjs";
import fs from "node:fs";
import assert from "node:assert/strict";
function qualifyOcean(d){
 const eq=(x,y)=>JSON.stringify(x)===JSON.stringify(y),assert=(v,m)=>{if(!v)throw Error(m)};
 const keys=d.OCEAN,types=d.ARCHETYPES,seeds=[0,1,2,3,4,42,99,2026],actors=["amina","marc","estelle","noor","player"];
 const initial=Object.fromEntries(keys.map(k=>[k,50]));
 const events={strain:Array(60).fill("service-strain"),recovery:[...Array(24).fill("service-strain"),...Array(36).fill("service-recovery")],quiet:Array(60).fill(null),cooperation:Array(60).fill("heard")};
 function isolated(type,seed,history,custom=false){
  let s=d.start(seed,"reference","ocean",type),p=s.profiles.player;
  if(custom){p.traits={...initial};p.coefficients={plasticity:50,sensitivity:50,resilience:50,persistence:65,inertia:50,adaptability:50};}
  const begin={...p.traits};const trace=[];let maxStep=0;
  for(let i=1;i<=history.length;i++){s.month=i;const before={...p.traits};if(history[i-1]){const source=d.causal(s,"fixture",[],{});d.observePerson(s,"player",history[i-1],source,"public");}d.closePersonalMonth(s);for(const k of keys)maxStep=Math.max(maxStep,Math.abs(p.traits[k]-before[k]));if(i%12===0)trace.push({year:i/12,...p.traits,stress:p.stress,plasticity:p.coefficients.plasticity});}
  return {begin,trace,final:{...p.traits},maxStep};
 }
 let runs=0,quiet=0,recovery=0,limitCases=0,axisChanges=Object.fromEntries(keys.map(k=>[k,0]));
 for(const type of types)for(const seed of seeds)for(const [name,history] of Object.entries(events)){
  const a=isolated(type,seed,history);assert(eq(a,isolated(type,seed,history)),"isolated replay");runs++;
  assert(a.maxStep<=2&&keys.every(k=>Number.isInteger(a.final[k])&&a.final[k]>=5&&a.final[k]<=95),"bounds");
  if(name==="quiet"){assert(eq(a.begin,a.final),"quiet drift");quiet++;}
  if(name==="recovery"){assert(a.trace[4].neuroticism<=a.trace[1].neuroticism,"recovery N");recovery++;}
  if(keys.some(k=>a.final[k]===5||a.final[k]===95))limitCases++;
  for(const k of keys)if(a.final[k]!==a.begin[k])axisChanges[k]++;
 }
 const traces=Object.fromEntries(Object.entries(events).map(([name,history])=>[name,isolated("INTJ",42,history,true)]));
 // Trait sensitivity: only one axis changes, same observed event and utility candidates.
 const sensitivity={};for(const k of keys){const a={...initial,[k]:20},b={...initial,[k]:80};const appA=d.oceanAppraisal(a,"service-strain","noor"),appB=d.oceanAppraisal(b,"service-strain","noor");
  const ua=d.oceanUtility({traits:a},{kind:"mutual-aid"}),ub=d.oceanUtility({traits:b},{kind:"mutual-aid"});const va=d.oceanUtility({traits:a},{kind:"trade-pressure"}),vb=d.oceanUtility({traits:b},{kind:"trade-pressure"});
  assert(!eq(appA,appB)||ua!==ub||va!==vb,"inactive axis "+k);sensitivity[k]={appraisalChanges:!eq(appA,appB),mutualAidUtility:[ua,ub],tradePressureUtility:[va,vb]};}
 let full=0,freedom=0,causalEdges=0,observationCount=0,distinct=new Set(),saveChecks=0,privateChecks=0,duplicateChecks=0;
 function play(type,seed,policy,measure){
  let s=d.tick(d.start(seed,"reference","ocean",type));
  while(!s.ended){const a=d.options(s),clone=JSON.parse(JSON.stringify(s));for(const p of Object.values(clone.profiles))for(const k of keys)p.traits[k]=95;
   assert(eq(a,d.options(clone)),"freedom");if(measure)freedom++;
   const action=a.length===1?a[0]:policy==="repair"&&a.includes("repair")?"repair":policy==="defer"?"defer":"respond";
   const n=d.act(s,action);if(measure&&s.month===6){assert(eq(n,d.act(JSON.parse(JSON.stringify(s)),action)),"serialized resume");saveChecks++;}
   s=n.ended?n:d.tick(n);
  }
  assert(s.choices.length===12&&s.budget+s.committed===6,"terminal");for(const p of Object.values(s.profiles)){assert(eq(Object.keys(p.traits),keys)&&eq(Object.keys(p.evidence),keys)&&eq(Object.keys(p.residual),keys),"OCEAN-only");assert(eq(p.values,{publicService:70,proceduralIntegrity:70}),"values drift");}
  const ids=new Map(s.causalNodes.map((n,i)=>[n.id,i]));assert(s.causalEdges.every(e=>ids.has(e.from)&&ids.has(e.to)&&ids.get(e.from)<ids.get(e.to)),"DAG");if(measure){causalEdges+=s.causalEdges.length;observationCount+=s.causalNodes.filter(n=>n.kind==="person-observation").length;}return s;
 }
 for(const type of types)for(const seed of [0,42])for(const policy of ["repair","respond","defer"]){const a=play(type,seed,policy,true);assert(eq(a,play(type,seed,policy,false)),"full replay");full++;distinct.add(JSON.stringify([a.profiles.player.traits,a.events.filter(e=>e.type==="scene")]));}
 let z=d.start(42,"reference","ocean");z.month=1;const cause=d.causal(z,"fixture",[],{});assert(d.observePerson(z,"noor","heard",cause,"public"),"public");const before=JSON.stringify(z);assert(!d.observePerson(z,"noor","heard",cause,"public")&&JSON.stringify(z)===before,"duplicate");duplicateChecks++;assert(!d.observePerson(z,"marc","heard",cause,"private:noor")&&JSON.stringify(z)===before,"private");privateChecks++;
 return {isolatedRuns:runs,isolatedReplays:runs,quiet,recovery,limitCases,axisChanges,sensitivity,traces,fullLab:{runs:full,replays:full,actorTrajectories:full*actors.length,freedom,causalEdges,observationCount,distinct:distinct.size,saveChecks,privateChecks,duplicateChecks},limits:"Fictional OCEAN-inspired gameplay parameters, not a validated psychological test or MBTI crosswalk. N is trait emotional reactivity, distinct from current stress. No clinical or political inference. Four event histories, 60 months isolated; full lab 12 months. Utility selection for Noor only. No human, browser, native CI or production persistence."};
}
const report=qualifyOcean(d);assert.deepEqual(report,JSON.parse(fs.readFileSync(new URL("./ocean-report.json",import.meta.url),"utf8")));console.log(JSON.stringify(report,null,2));
