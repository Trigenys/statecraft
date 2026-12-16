import * as d from "../p06-lab03/rules.mjs";
import * as old from "./baseline-lab03.mjs";
import fs from "node:fs";
import assert from "node:assert/strict";
function algorithms(d,old){
 const assert=(x,m)=>{if(!x)throw Error(m)},eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b),seeds=[...Array.from({length:60},(_,i)=>i),99,2026,9999,4294967295],pasts=["reference","dialogue"];
 const step=(s,a)=>{const n=d.act(s,a);return n.ended?n:d.tick(n);};
 const outcome=s=>[s.service,s.budget,s.memories.filter(m=>m.actor==="noor"&&m.kind==="heard").length-s.memories.filter(m=>m.actor==="noor"&&m.kind==="unanswered").length,-s.requests.length];
 const dominates=(a,b)=>a.every((x,i)=>x>=b[i])&&a.some((x,i)=>x>b[i]);
 const score=s=>{const [service,budget,trust,backlog]=outcome(s);return 3*service+budget+0.5*trust+0.25*backlog;};
 const policy=(name,s)=>{let a=d.options(s),r=s.requests.find(r=>r.id===s.scene);if(a.length===1)return a[0];if(name==="repair-first"&&a.includes("repair"))return "repair";if(name==="dialogue")return "respond";if(name==="defer")return "defer";if(name==="delegate")return "delegate";if(name==="decline")return "decline";return r?.actor==="noor"?"respond":a.includes("repair")?"repair":"delegate";};
 const names=["repair-first","dialogue","defer","delegate","decline","mixed"];
 function play(seed,prior,name,experiment=true){let s=d.tick(d.start(seed,prior,experiment));let decisions=[];while(!s.ended){const a=policy(name,s);decisions.push(a);s=step(s,a);}return {s,decisions};}
 const sig=s=>JSON.stringify([outcome(s),s.events.filter(e=>e.type==="scene").map(e=>[e.month,e.actor,e.detail])]);
 function entropy(counts){const n=[...counts.values()].reduce((a,b)=>a+b,0);return -[...counts.values()].reduce((a,b)=>a+b/n*Math.log2(b/n),0);}
 function lev(a,b){let row=Array.from({length:b.length+1},(_,i)=>i);for(let i=1;i<=a.length;i++){let next=[i];for(let j=1;j<=b.length;j++)next[j]=Math.min(next[j-1]+1,row[j]+1,row[j-1]+(a[i-1]===b[j-1]?0:1));row=next;}return row[b.length];}
 const freq=new Map(),material=new Map(),stats=Object.fromEntries(names.map(n=>[n,{runs:0,sums:[0,0,0,0],repairs:0,pareto:0}]));let cases=0,materialDivergence=0,historyDivergence=0,causalNodes=0,causalEdges=0,deliveries=0,pairedDistance=0,dominances=0,baselineReplay=0;
 const trace=s=>s.events.filter(e=>e.type==="scene").map(e=>e.month+":"+e.actor+":"+e.detail);
 for(const seed of seeds)for(const prior of pasts){
  cases++;const runs=names.map(n=>play(seed,prior,n));for(let i=0;i<runs.length;i++){
   const {s}=runs[i],v=outcome(s),p=stats[names[i]];assert(eq(runs[i],play(seed,prior,names[i])),"experiment replay");assert(s.budget+s.committed===6&&s.repairAuthority>=0&&s.pendingRepairs.length===0,"resources/terminal");p.runs++;p.sums=p.sums.map((x,j)=>x+v[j]);p.repairs+=s.causalNodes.filter(x=>x.kind==="repair-authorized").length;
   if(!runs.some(x=>dominates(outcome(x.s),v)))p.pareto++;
   for(const x of runs)if(dominates(v,outcome(x.s)))dominances++;
   const k=sig(s);freq.set(k,(freq.get(k)||0)+1);const mk=JSON.stringify(v.slice(0,2));material.set(mk,(material.get(mk)||0)+1);
   const ids=new Map(s.causalNodes.map((n,j)=>[n.id,j]));assert(s.causalEdges.every(e=>ids.has(e.from)&&ids.has(e.to)&&ids.get(e.from)<ids.get(e.to)),"causal DAG");for(const n of s.causalNodes.filter(n=>n.kind==="repair-delivered")){const parents=s.causalEdges.filter(e=>e.to===n.id);assert(parents.length===1&&s.causalNodes[ids.get(parents[0].from)].kind==="repair-scheduled","delivery provenance");deliveries++;}
   causalNodes+=s.causalNodes.length;causalEdges+=s.causalEdges.length;
  }
  const [repair,dialogue]=runs;assert(eq(repair.s.events.filter(e=>e.type==="world"),dialogue.s.events.filter(e=>e.type==="world")),"external stream");if(!eq(outcome(repair.s).slice(0,2),outcome(dialogue.s).slice(0,2)))materialDivergence++;
  pairedDistance+=lev(trace(repair.s),trace(dialogue.s));
  const baseline=play(seed,prior,"dialogue",false).s;let z=old.start(seed,prior);for(let i=0;i<12;i++){z=old.tick(z);z=old.act(z,z.scene?"respond":"wait");}for(const k of ["budget","committed","service","events","choices","memories","requests"])assert(eq(baseline[k],z[k]),"original baseline drift "+k);baselineReplay++;
 }
 for(const seed of seeds){const a=play(seed,"reference","dialogue").s,b=play(seed,"dialogue","dialogue").s;if(!eq(trace(a),trace(b)))historyDivergence++;}
 // Bounded exact DFS: compare action-conditioned sets of terminal outcome vectors at six-month suffix.
 let dfsNodes=0,dfsLeaves=0,decisionRoots=0,meaningfulRoots=0,uniqueBranchSets=0;const roots=[];
 for(const seed of [0,1,2,3,4,42,99,2026]){let s=d.tick(d.start(seed,"reference",true));while(s.month<9)s=step(s,policy("mixed",s));roots.push(s);}
 function dfs(s,set){dfsNodes++;if(s.ended){dfsLeaves++;set.add(JSON.stringify(outcome(s)));return;}for(const a of d.options(s))dfs(step(s,a),set);}
 for(const s of roots){const actions=d.options(s),sets=actions.map(a=>{let set=new Set();dfs(step(s,a),set);return JSON.stringify([...set].sort());});if(actions.length>1){decisionRoots++;const distinct=new Set(sets).size;uniqueBranchSets+=distinct;if(distinct>1)meaningfulRoots++;}}
 // UCT on deterministic known-seed diagnostic state. Bounded iterations, no gameplay AI claim.
 function mcts(root,iterations){
  let expanded=0;const make=(s,parent=null,action=null)=>({s,parent,action,n:0,w:0,children:[],untried:d.options(s).slice()});const top=make(root);
  for(let i=0;i<iterations;i++){let n=top;while(!n.s.ended&&!n.untried.length&&n.children.length){n=n.children.reduce((a,b)=>{const u=x=>x.w/x.n+Math.sqrt(2*Math.log(n.n)/x.n);return u(b)>u(a)?b:a;});}
   if(!n.s.ended&&n.untried.length){const a=n.untried.shift(),child=make(step(n.s,a),n,a);n.children.push(child);n=child;expanded++;}
   let s=n.s,j=0;while(!s.ended){const opts=d.options(s);s=step(s,opts[d.rnd(root.seed,i+1,1000+j++)%opts.length]);}
   const value=score(s);for(let x=n;x;x=x.parent){x.n++;x.w+=value;}
  }
  const best=top.children.reduce((a,b)=>!a||b.n>a.n?b:a,null);
  return {action:best?.action??null,expanded,visits:top.n};
 }
 let mctsRuns=0,mctsReplays=0,mctsExpansions=0,mctsScore=0,mixedScore=0;
 for(const seed of [0,1,2,3,4,42,99,2026]){let s=d.tick(d.start(seed,"reference",true)),base=s;while(!s.ended){let result=mcts(s,64);assert(eq(result,mcts(s,64)),"MCTS deterministic");assert(d.options(s).includes(result.action),"MCTS legal");mctsRuns++;mctsReplays++;mctsExpansions+=result.expanded;s=step(s,result.action);}while(!base.ended)base=step(base,policy("mixed",base));mctsScore+=score(s);mixedScore+=score(base);}
 return {cases,experimentRuns:cases*names.length,baselineReplay,agency:{dfsNodes,dfsLeaves,decisionRoots,meaningfulRoots,uniqueBranchSets,mctsRuns,mctsReplays,mctsExpansions,mctsScore,mixedScore,limits:"DFS months 9–12 on eight roots; UCT 64 iterations, eight seeds, full-state diagnostic oracle, illustrative scalar reward"},emergence:{causalNodes,causalEdges,deliveries,materialDivergence,pairedCases:cases,historyDivergence,historyCases:seeds.length},replayability:{distinctSignatures:freq.size,entropyBits:entropy(freq),distinctMaterialOutcomes:material.size,materialEntropyBits:entropy(material),meanPairedSceneEditDistance:pairedDistance/cases},balance:{objectives:["service","remaining budget","Noor heard-minus-unanswered","negative pending requests"],stats,orderedDominancePairs:dominances,limits:"No calibrated objective weights or universal dominance claim; Pareto per seed/history across six fixed policies"},gameFeel:{status:"HUMAN_TEST_REQUIRED"}};
}
const control=algorithms(d,old);assert.deepEqual(control,JSON.parse(fs.readFileSync(new URL("./algorithm-report.json",import.meta.url),"utf8")));
const wrap={...d,start:(seed,history,experiment)=>d.start(seed,history,experiment===true?"feedback":experiment)};
function feedbackChecks(d){
 const eq=(x,y)=>JSON.stringify(x)===JSON.stringify(y),assert=(v,m)=>{if(!v)throw Error(m)};
 const step=(s,a)=>{const n=d.act(s,a);return n.ended?n:d.tick(n);};
 const seeds=[...Array.from({length:60},(_,i)=>i),99,2026,9999,4294967295];
 let cases=0,eligible=0,changedScenes=0,changedPressure=0,changedActivity=0,changedBudget=0,feedbackRequests=0,multiParent=0,quiet=0,clipped=0,pairedNarrative=0;const kinds={},sample=[];
 const sceneTrace=s=>s.events.filter(e=>e.type==="scene").map(e=>[e.month,e.actor,e.detail]);
 const exogenous=s=>s.events.filter(e=>e.type==="world");
 const policy=(s,repair)=>d.options(s).includes("repair")&&repair?"repair":s.scene?"respond":"wait";
 function finish(s,first){let n=first?step(s,first):s;while(!n.ended)n=step(n,policy(n,false));return n;}
 function play(seed,h,repair){let s=d.tick(d.start(seed,h,"feedback"));while(!s.ended)s=step(s,policy(s,repair));return s;}
 for(const seed of seeds)for(const h of ["reference","dialogue"]){
  const a=play(seed,h,true),b=play(seed,h,false);cases++;assert(eq(exogenous(a),exogenous(b)),"external drift");if(!eq(sceneTrace(a),sceneTrace(b)))pairedNarrative++;
  for(const z of [a,b]){assert(z.publicReports.length===12&&z.pendingRepairs.length===0&&z.budget+z.committed===6,"terminal");const nodes=new Map(z.causalNodes.map(n=>[n.id,n]));for(const e of z.causalEdges)assert(nodes.has(e.from)&&nodes.has(e.to)&&nodes.get(e.from).month<=nodes.get(e.to).month,"edge order");
   for(const n of z.causalNodes){const edges=z.causalEdges.filter(e=>e.to===n.id);if(edges.length>1)multiParent++;if(n.kind==="initiative"&&/trade-pressure|service-hearing|budget-pressure|recovery-dialogue/.test(n.request)){feedbackRequests++;const k=n.request.split(":")[1];kinds[k]=(kinds[k]||0)+1;assert(edges.length>0,"feedback provenance");}if(n.kind==="pressure-update"&&(n.after===0||n.after===6))clipped++;}
   quiet+=z.events.filter(e=>e.type==="quiet").length;
  }
  let s=d.tick(d.start(seed,h,"feedback"));while(!s.ended&&!d.options(s).includes("repair"))s=step(s,policy(s,false));if(s.ended)continue;eligible++;const x=finish(s,"repair"),y=finish(s,"respond");assert(eq(exogenous(x),exogenous(y)),"single-action external drift");const sc=!eq(sceneTrace(x),sceneTrace(y)),pr=x.pressure!==y.pressure,ac=!eq(x.publicReports,y.publicReports),bu=x.budget!==y.budget;
  if(sc)changedScenes++;if(pr)changedPressure++;if(ac)changedActivity++;if(bu)changedBudget++;if(sc&&sample.length<3)sample.push({seed,history:h,month:s.month,repair:{service:x.service,budget:x.budget,pressure:x.pressure,scenes:sceneTrace(x)},dialogue:{service:y.service,budget:y.budget,pressure:y.pressure,scenes:sceneTrace(y)}});
 }
 return {cases,pairedNarrative,eligibleSingleActionCases:eligible,changedScenes,changedPressure,changedActivity,changedBudget,feedbackRequests,multiParent,quiet,clippedPressureUpdates:clipped,kinds,sample,limits:"Synthetic activity index and pressure are local proxies, not actual economic or opinion models. Single action intervention at first eligible repair, then same respond-if-scene policy. Narrative differences can include timing."};
}
const report={algorithms:algorithms(wrap,old),feedback:feedbackChecks(d)};assert.deepEqual(report,JSON.parse(fs.readFileSync(new URL("./feedback-report.json",import.meta.url),"utf8")));console.log(JSON.stringify(report,null,2));
