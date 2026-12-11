import * as d from "../p06-lab03/rules.mjs";
import * as old from "./personality-v1.mjs";
import fs from "node:fs";
import assert from "node:assert/strict";
function qualifyPlasticity(d,old){
 const assert=(v,m)=>{if(!v)throw Error(m)},eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),traits=["caution","empathy","assertiveness","openness"];
 const types=d.ARCHETYPES,seeds=[0,1,2,3,4,42,99,2026],years=5;
 function isolated(api,type,seed,events,custom=null){
  let s=api.start(seed,"reference",api===old?"personality":"plasticity",type);let p=s.profiles.player;
  if(custom)custom(p);
  const initial={traits:{...p.traits},rate:p.coefficients?.plasticity??null};let trace=[],maxStep=0;
  for(let i=1;i<=events.length;i++){s.month=i;const before={...p.traits};if(events[i-1]){const e=api.causal(s,"fixture-event",[],{});api.observePerson(s,"player",events[i-1],e,"public");}api.closePersonalMonth(s);for(const k of traits)maxStep=Math.max(maxStep,Math.abs(p.traits[k]-before[k]));if(i%12===0)trace.push({year:i/12,...p.traits,stress:p.stress,cooperation:p.cooperation,rate:p.coefficients?.plasticity??null});}
  return {initial,trace,maxStep,final:{...p.traits},p};
 }
 const strain=Array(60).fill("unanswered"),recover=[...Array(24).fill("unanswered"),...Array(36).fill("service-recovery")],quiet=Array(60).fill(null),events=[strain,recover,quiet];
 let isolatedRuns=0,isolatedReplays=0,quietChecks=0,rateChange=0,atLimit=0,legacyAtLimit=0,maxStep=0,recoveryChecks=0;
 const archetypes={},matched=[];
 for(const type of types){
  const rates=[],shifts=[],finalRates=[];for(const seed of seeds){
   for(let j=0;j<events.length;j++){
    const a=isolated(d,type,seed,events[j]);assert(eq(a,isolated(d,type,seed,events[j])),"isolated replay");isolatedRuns++;isolatedReplays++;maxStep=Math.max(maxStep,a.maxStep);assert(a.maxStep<=2,"monthly cap");assert(traits.every(k=>a.final[k]>=5&&a.final[k]<=95),"soft bounds");
    if(j===0){rates.push(a.initial.rate);shifts.push(traits.reduce((n,k)=>n+Math.abs(a.final[k]-a.initial.traits[k]),0));finalRates.push(a.p.coefficients.plasticity);if(a.initial.rate!==a.p.coefficients.plasticity)rateChange++;if(traits.some(k=>a.final[k]===5||a.final[k]===95))atLimit++;
     const b=isolated(old,type,seed,strain,p=>{p.traits={...a.initial.traits};});if(traits.some(k=>b.final[k]===0||b.final[k]===100))legacyAtLimit++;matched.push({type,seed,old:b.final,new:a.final});
    }
    if(j===1){assert(a.trace[4].openness>=a.trace[1].openness,"openness recovery");recoveryChecks++;}
    if(j===2){assert(eq(a.final,a.initial.traits)&&a.p.coefficients.plasticity===a.initial.rate,"quiet drift");quietChecks++;}
   }
  }const mean=a=>a.reduce((x,y)=>x+y,0)/a.length;archetypes[type]={initialRateMean:mean(rates),initialRateMin:Math.min(...rates),initialRateMax:Math.max(...rates),meanTraitShift:mean(shifts),finalRateMean:mean(finalRates)};
 }
 // Only rate varies, same initial traits, sensitivity, resilience, persistence and inertia.
 const speed={};for(const rate of [25,50,80]){const a=isolated(d,"INTJ",42,Array(60).fill("heard"),p=>{p.traits=Object.fromEntries(traits.map(k=>[k,50]));p.coefficients={plasticity:rate,sensitivity:50,resilience:50,persistence:65,inertia:50,adaptability:50};});speed[rate]=a.trace;}
 assert(speed[80][0].openness>speed[25][0].openness,"rate effect");
 // Full 12-month lab, all 16 player archetypes with two seeds and three policies.
 let runs=0,freedom=0,causalChecks=0,distinct=0,privateChecks=0,duplicateChecks=0;
 const signatures=new Set();
 function play(type,seed,policy,measure){
  let s=d.tick(d.start(seed,"reference","plasticity",type));while(!s.ended){const a=d.options(s),t=JSON.parse(JSON.stringify(s));for(const p of Object.values(t.profiles)){p.coefficients.plasticity=85;p.stress=100;for(const k of traits)p.traits[k]=95;}assert(eq(a,d.options(t)),"freedom");if(measure)freedom++;
   const action=a.length===1?a[0]:policy==="repair"&&a.includes("repair")?"repair":policy==="defer"?"defer":"respond";s=d.act(s,action);if(!s.ended)s=d.tick(s);
  }assert(s.choices.length===12&&s.budget+s.committed===6,"terminal");const ids=new Map(s.causalNodes.map((n,i)=>[n.id,i]));assert(s.causalEdges.every(e=>ids.has(e.from)&&ids.has(e.to)&&ids.get(e.from)<ids.get(e.to)),"causal DAG");if(measure)causalChecks+=s.causalEdges.length;return s;
 }
 for(const type of types)for(const seed of [0,42])for(const policy of ["repair","respond","defer"]){const a=play(type,seed,policy,true);assert(eq(a,play(type,seed,policy,false)),"full replay");runs++;signatures.add(JSON.stringify([a.profiles.player.traits,a.profiles.player.coefficients,a.events.filter(e=>e.type==="scene")]));}
 let z=d.start(42,"reference","plasticity");z.month=1;const cause=d.causal(z,"fixture",[],{});assert(d.observePerson(z,"noor","heard",cause,"public"),"public");const before=JSON.stringify(z);assert(!d.observePerson(z,"noor","heard",cause,"public")&&JSON.stringify(z)===before,"duplicate");duplicateChecks++;assert(!d.observePerson(z,"marc","heard",cause,"private:noor")&&JSON.stringify(z)===before,"private");privateChecks++;
 return {archetypes,isolatedRuns,isolatedReplays,years,quietChecks,recoveryChecks,rateChange,atLimit,legacyAtLimit,matchedCases:matched.length,maxStep,speed,fullLab:{runs,replays:runs,freedom,causalChecks,distinctSignatures:signatures.size,duplicateChecks,privateChecks},limits:"Fictional 16 presets, overlapping initial rate distributions, not empirical MBTI or validated Big Five. Six coefficients configured; inertia, sensitivity, resilience, persistence, adaptability and plasticity affect specific paths. Fixed convictions and initial archetype label; no inferred real personality. Five-year tests are isolated, full lab one year only; 0/100 cannot occur for traits by construction, 5/95 saturation remains observable. No browser, native CI or human test."};
}
const report=qualifyPlasticity(d,old);assert.deepEqual(report,JSON.parse(fs.readFileSync(new URL("./plasticity-report.json",import.meta.url),"utf8")));console.log(JSON.stringify(report,null,2));
