import fs from "node:fs";
import assert from "node:assert/strict";
function verify(d,features,realms,requirements,game){
 const fm=new Map(features.features.map(x=>[x.id,x])),rm=new Map(realms.realms.flatMap(x=>x.features.map(y=>[y,x.id]))),am=new Map(d.aggregates.map(x=>[x.id,x])),mapping=new Map(),cm=new Map(d.cases.map(x=>[x.id,x])),tm=new Set(requirements.tests.map(x=>x.id)),jm=new Set(game.journeys.map(x=>x.id));
 if(am.size!==d.aggregates.length||cm.size!==d.cases.length)throw Error("duplicate id");
 for(const a of d.aggregates){if(!a.key||!a.invariant||!a.scope)throw Error("missing aggregate fields");for(const id of a.features){if(mapping.has(id)||!fm.has(id)||rm.get(id)!==a.realm)throw Error("aggregate feature "+id);mapping.set(id,a.id)}}
 if(mapping.size!==fm.size)throw Error("unmapped feature");
 const slice=features.features.filter(x=>x.stage==="SLICE");if(d.cases.length!==slice.length||new Set(d.cases.map(x=>x.feature)).size!==slice.length||slice.some(x=>!d.cases.some(c=>c.feature===x.id)))throw Error("slice coverage");
 const events=new Set(),actions=new Set();
 for(const c of d.cases){if(c.aggregate!==mapping.get(c.feature)||c.realm!==rm.get(c.feature)||!tm.has(c.test)||!c.guard||!c.effect||!c.failure||actions.has(c.action))throw Error("case "+c.id);actions.add(c.action);if(c.kind==="COMMAND"&&!c.event||c.kind!=="COMMAND"&&c.event)throw Error("event shape");if(c.event)events.add(c.event)}
 for(const l of d.lifecycles){if(!am.has(l.aggregate)||!l.command||!l.guard||!l.from||!l.to||events.has(l.event)||actions.has(l.command))throw Error("lifecycle "+l.id);events.add(l.event);actions.add(l.command)}
 for(const x of d.flows){if(!x.policy||!x.failure||x.cases.some(y=>!cm.has(y))||x.journeys.some(y=>!jm.has(y))||x.events.some(y=>!events.has(y)))throw Error("flow "+x.id)}
 if(d.deferredFeatures.length!==features.features.length-slice.length||d.deferredFeatures.some(x=>fm.get(x.feature)?.stage=== "SLICE"||mapping.get(x.feature)!==x.aggregate))throw Error("deferred coverage");
 return{status:"PASS",aggregateCandidates:d.aggregates.length,featuresMapped:mapping.size,sliceCases:d.cases.length,sliceTotal:slice.length,deferredBoundaries:d.deferredFeatures.length,primaryCommands:d.cases.filter(x=>x.kind==="COMMAND").length,nonMutatingOrPresentationCases:d.cases.filter(x=>x.kind!=="COMMAND").length,lifecycleDetails:d.lifecycles.length,eventNames:events.size,flows:d.flows.length,sourceMachines:d.sourceMachines.length,hotspots:d.hotspots.length,glossary:d.glossary.length,checks:["feature-owner-aggregate mapping","slice case coverage","test references","unique action/event names","flow references","deferred boundary mapping"],limits:"Reference and structure checks only. Candidate boundaries not accepted, guards not executable, cross-aggregate consistency and country rules unqualified."};
}
const load=p=>JSON.parse(fs.readFileSync(new URL(p,import.meta.url),"utf8"));
const report=verify(load("./domain-model.json"),load("../../features.json"),load("./realms.json"),load("../product/requirements.json"),load("../game-design/game-rules.json"));assert.deepEqual(report,load("./domain-checks.json"));console.log(JSON.stringify(report,null,2));
