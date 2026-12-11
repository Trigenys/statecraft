import * as d from "../p06-lab03/rules.mjs";
import fs from "node:fs";
import assert from "node:assert/strict";
function qualifyPersonality(d){
 const eq=(x,y)=>JSON.stringify(x)===JSON.stringify(y),assert=(v,m)=>{if(!v)throw Error(m)};
 const seeds=[...Array.from({length:60},(_,i)=>i),99,2026,9999,4294967295],actors=["amina","marc","estelle","noor","player"],traits=["caution","empathy","assertiveness","openness"],initial=d.makeProfiles();
 const policy=(name,s)=>{const a=d.options(s);if(a.length===1)return a[0];if(name==="repair"&&a.includes("repair"))return "repair";return name==="defer"?"defer":name==="decline"?"decline":"respond";};
 const step=(s,a)=>{const n=d.act(s,a);return n.ended?n:d.tick(n);};
 function play(seed,h,name){let s=d.tick(d.start(seed,h,"personality"));while(!s.ended)s=step(s,policy(name,s));return s;}
 let runs=0,changedActors=0,playerChanged=0,traitRevisions=0,observations=0,appraisals=0,pairedPlayer=0,pairedNoor=0,pairedScenes=0,legalChecks=0,negative=0,personChoices=0;const distributions={},sample={};
 for(const seed of seeds)for(const h of ["reference","dialogue"]){
  const x={};for(const name of ["repair","respond","defer","decline"]){const s=play(seed,h,name);assert(eq(s,play(seed,h,name)),"replay");runs++;x[name]=s;
   const st=distributions[name]??={runs:0,playerCaution:0,playerEmpathy:0,noorCaution:0,noorOpenness:0,noorCooperation:0,playerStress:0,mutualAid:0,tradePressure:0};st.runs++;
   for(const id of actors){const p=s.profiles[id];assert(eq(p.values,initial[id].values),"values changed without choice");assert(p.history.length===p.seen.length,"duplicate history");const dif=traits.some(t=>p.traits[t]!==initial[id].traits[t]);if(dif)changedActors++;if(id==="player"&&dif)playerChanged++;
    for(const t of traits)assert(Math.abs(p.traits[t]-initial[id].traits[t])<=12,"monthly trait cap");
   }
   for(const n of s.causalNodes){if(n.kind==="trait-revision")traitRevisions++;if(n.kind==="person-observation")observations++;if(n.kind==="person-appraisal")appraisals++;if(n.kind==="initiative"&&/mutual-aid|trade-pressure/.test(n.request))personChoices++;}
   const order=new Map(s.causalNodes.map((n,i)=>[n.id,i]));assert(s.causalEdges.every(e=>order.has(e.from)&&order.has(e.to)&&order.get(e.from)<order.get(e.to)),"DAG");
   st.playerCaution+=s.profiles.player.traits.caution;st.playerEmpathy+=s.profiles.player.traits.empathy;st.noorCaution+=s.profiles.noor.traits.caution;st.noorOpenness+=s.profiles.noor.traits.openness;st.noorCooperation+=s.profiles.noor.cooperation;st.playerStress+=s.profiles.player.stress;st.mutualAid+=s.events.filter(e=>e.type==="initiative"&&e.detail==="mutual-aid").length;st.tradePressure+=s.events.filter(e=>e.type==="initiative"&&e.detail==="trade-pressure").length;
   if(seed===0&&h==="reference")sample[name]=Object.fromEntries(["player","noor","estelle"].map(id=>[id,{traits:s.profiles[id].traits,stress:s.profiles[id].stress,cooperation:s.profiles[id].cooperation}]));
  }
  assert(eq(x.repair.events.filter(e=>e.type==="world"),x.respond.events.filter(e=>e.type==="world")),"exogenous drift");
  if(!eq(x.respond.profiles.player.traits,x.defer.profiles.player.traits))pairedPlayer++;if(!eq(x.respond.profiles.noor.traits,x.defer.profiles.noor.traits))pairedNoor++;if(!eq(x.repair.events.filter(e=>e.type==="scene"),x.respond.events.filter(e=>e.type==="scene")))pairedScenes++;
  // Personality does not modify the set of player options for the same external state.
  let s=d.tick(d.start(seed,h,"personality"));while(!s.ended){let t=JSON.parse(JSON.stringify(s));for(const p of Object.values(t.profiles)){p.stress=100;p.cooperation=0;for(const k of traits)p.traits[k]=100-p.traits[k];}assert(eq(d.options(s),d.options(t)),"player freedom");legalChecks++;s=step(s,policy("repair",s));}
 }
 // Isolated same-event appraisal and unauthorized/duplicate exposure, not a population survey.
 let s=d.start(42,"reference","personality");s.month=1;const event=d.causal(s,"fixture-event",[],{});
 assert(d.observePerson(s,"amina","service-strain",event,"public"),"public exposure");assert(d.observePerson(s,"estelle","service-strain",event,"public"),"public exposure");
 assert(s.profiles.amina.cooperation>s.profiles.estelle.cooperation&&s.profiles.amina.stress<s.profiles.estelle.stress,"different appraisal");
 const before=JSON.stringify(s);assert(!d.observePerson(s,"amina","service-strain",event,"public")&&JSON.stringify(s)===before,"duplicate");negative++;
 assert(!d.observePerson(s,"noor","service-strain",event,"private:marc")&&JSON.stringify(s)===before,"unknown private observation");negative++;
 // Five-year isolated trait evolution, one source per month, bounded adaptation and reversal.
 function long(events){let z=d.start(42,"reference","personality"),trace=[];for(let i=1;i<=events.length;i++){z.month=i;const cause=d.causal(z,"fixture-event",[],{});if(events[i-1])d.observePerson(z,"noor",events[i-1],cause,"public");d.closePersonalMonth(z);if(i%12===0)trace.push({year:i/12,...z.profiles.noor.traits,stress:z.profiles.noor.stress,cooperation:z.profiles.noor.cooperation});}return trace;}
 const longStrain=long(Array(60).fill("service-strain")),recovery=long([...Array(24).fill("service-strain"),...Array(36).fill("service-recovery")]),quiet=long(Array(60).fill(null));
 assert(recovery[4].openness>recovery[1].openness,"recovery");assert(traits.every(k=>quiet[4][k]===initial.noor.traits[k]),"quiet trait drift");
 // Distinct personalities can select different initiatives in identical situation; no-op possible.
 const selections={};for(const seed of seeds){let z=d.start(seed,"reference","personality");z.month=5;const opts=[{kind:"trade-pressure",base:12,trait:"assertiveness",coop:-1,stress:1,offset:1,urgency:4},{kind:"mutual-aid",base:12,trait:"empathy",coop:1,stress:-1,offset:2,urgency:3}];for(const [name,cooperation,stress] of [["cooperative",90,5],["strained",10,90],["neutral",50,50]]){z.profiles.noor.cooperation=cooperation;z.profiles.noor.stress=stress;const k=d.selectPersonalInitiative(z,"noor",opts,710).kind??"no-op";const q=selections[name]??={};q[k]=(q[k]||0)+1;}}
 return {runs,replays:runs,actorTrajectories:runs*actors.length,changedActors,playerChanged,traitRevisions,observations,appraisals,pairedPlayer,pairedNoor,pairedScenes,pairedCases:seeds.length*2,legalChecks,negative,personChoices,distributions,sample,appraisalExample:{amina:{stress:s.profiles.amina.stress,cooperation:s.profiles.amina.cooperation},estelle:{stress:s.profiles.estelle.stress,cooperation:s.profiles.estelle.cooperation}},longHorizon:{strain:longStrain,recovery,quiet},selections,limits:"Fictional 4-trait model, not clinical or validated Big Five. Values are preserved; cooperation expectation is mutable, not political ideology. Five-year tests are isolated appraisal sequences, not full game years. Player state never limits options. NPC selector covers Noor under pressure only. No human/browser/native CI."};
}
const report=qualifyPersonality(d);assert.deepEqual(report,JSON.parse(fs.readFileSync(new URL("./personality-report.json",import.meta.url),"utf8")));console.log(JSON.stringify(report,null,2));
