import fs from "node:fs";
import assert from "node:assert/strict";
function verify(d,features,realms){
const fs=new Set(features.features.map(x=>x.id)),rs=new Set(realms.realms.map(x=>x.id));const rr=new Set(d.rules.map(x=>x.id));
if(rr.size!==d.rules.length)throw Error("rule ID");
for(const x of d.rules){if(!x.rule||!x.failure||!x.features.length||x.features.some(y=>!fs.has(y))||x.realms.some(y=>!rs.has(y)))throw Error("rule mapping "+x.id)}
const ids=new Set();let transitions=0;for(const m of d.machines){if(ids.has(m.id)||!rs.has(m.owner)||!m.states.includes(m.initial)||new Set(m.states).size!==m.states.length)throw Error("machine "+m.id);ids.add(m.id);let reach=new Set([m.initial]);for(const [a,b,g] of m.transitions){if(!m.states.includes(a)||!m.states.includes(b)||!g)throw Error("transition "+m.id);transitions++;}let changed=true;while(changed){changed=false;for(const [a,b] of m.transitions)if(reach.has(a)&&!reach.has(b)){reach.add(b);changed=true}}if(reach.size!==m.states.length)throw Error("unreachable "+m.id);}
const jj=new Set(d.journeys.map(x=>x.id));if(jj.size!==d.journeys.length||jj.size<10)throw Error("journey count");for(const j of d.journeys){if(j.rules.some(x=>!rr.has(x))||j.path.length<3||!j.alternative||!j.outcome)throw Error("journey "+j.id);}
const referenced=new Set(d.rules.flatMap(x=>x.features));const slice=features.features.filter(x=>x.stage==="SLICE");return {status:"PASS",rules:rr.size,machines:d.machines.length,states:d.machines.reduce((n,m)=>n+m.states.length,0),transitions,journeys:jj.size,parameters:d.parameters.length,gaps:d.gaps.length,featureLinks:referenced.size,featuresTotal:fs.size,unlinkedFeatures:features.features.filter(x=>!referenced.has(x.id)).map(x=>x.id),sliceLinked:slice.filter(x=>referenced.has(x.id)).length,sliceTotal:slice.length,checks:["rule and realm references","all machine states reachable structurally","valid transition endpoints","journey rule references and alternatives"],limits:"Structural verification only; guards, legal correctness, reachability under real business conditions and playability not executed."};
}
const load=p=>JSON.parse(fs.readFileSync(new URL(p,import.meta.url),"utf8"));
const report=verify(load("./game-rules.json"),load("../../features.json"),load("../domain/realms.json"));assert.deepEqual(report,load("./game-rules-checks.json"));console.log(JSON.stringify(report,null,2));
