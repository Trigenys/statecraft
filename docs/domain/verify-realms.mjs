import fs from "node:fs";
import assert from "node:assert/strict";
function verify(r,features){
 const realms=new Map(r.realms.map(x=>[x.id,x]));if(realms.size!==21||r.realms.filter(x=>x.kind!=="transversal").length!==20)throw Error("realm count");
 const fmap=new Map();const objects=new Map();
 for(const x of r.realms){for(const k of ["responsibility","invariant","excludes","disposition","owner"])if(!x[k])throw Error("realm field");for(const f of x.features){if(fmap.has(f))throw Error("duplicate feature owner");fmap.set(f,x.id);}for(const o of x.owned){if(objects.has(o))throw Error("duplicate authority "+o);objects.set(o,x.id);}}
 for(const f of features.features){if(realms.get(fmap.get(f.id))?.name!==f.realm)throw Error("feature mapping "+f.id);}if(fmap.size!==features.features.length)throw Error("orphans");
 const names=new Set(),ids=new Set();for(const c of r.contracts){if(ids.has(c.id)||names.has(c.name)||!realms.has(c.source)||!realms.has(c.target)||c.source===c.target||!["READ","COMMAND","EVENT"].includes(c.kind)||!c.payload.length||!c.trigger||!c.rule||!r.loopRationale[c.loop])throw Error("invalid contract "+c.id);ids.add(c.id);names.add(c.name);}
 for(const j of r.journeys)for(const step of j.steps)if(!names.has(step))throw Error("journey reference "+step);
 const graph=Object.fromEntries([...realms.keys()].map(x=>[x,[]]));
 for(const c of r.contracts)if(c.kind!=="READ")graph[c.source].push(c.target);
 // SCCs of cross-realm mutating/async relationships; cycles allowed only as scheduled feedback, no nested dispatch.
 let scc=[],unseen=new Set(realms.keys());function reach(start){const seen=new Set(),stack=[start];while(stack.length){let k=stack.pop();if(seen.has(k))continue;seen.add(k);stack.push(...graph[k]);}return seen;}
 while(unseen.size){let x=[...unseen][0];const a=reach(x);const group=[...unseen].filter(y=>a.has(y)&&reach(y).has(x));for(const y of group)unseen.delete(y);if(group.length>1)scc.push(group.sort());}
 const delivery=new Set();for(const f of features.features)for(const d of f.dependencies){let a=fmap.get(d),b=fmap.get(f.id);if(a!==b)delivery.add(a+"→"+b);}
 return{status:"PASS",realms:20,transversal:1,featuresMapped:fmap.size,ownedConceptLabels:objects.size,contracts:r.contracts.length,contractKinds:Object.fromEntries(["READ","COMMAND","EVENT"].map(k=>[k,r.contracts.filter(c=>c.kind===k).length])),journeys:r.journeys.length,annotatedContracts:r.contracts.length,runtimeSccs:scc,deliveryRealmEdges:delivery.size,checks:["unique realm and feature ownership","unique candidate concept labels","all endpoints and contract names valid","all contracts have loop/ordering rationale","critical sequence references resolve"],limits:"Semantic boundaries, payloads, compensation and cycle scheduling not proven; SCCs are declared feedback groups, not executable architecture. No database or production code."};
}
const r=JSON.parse(fs.readFileSync(new URL("./realms.json",import.meta.url),"utf8"));const f=JSON.parse(fs.readFileSync(new URL("../../features.json",import.meta.url),"utf8"));const out=verify(r,f);assert.deepEqual(out,JSON.parse(fs.readFileSync(new URL("./realm-checks.json",import.meta.url),"utf8")));console.log(JSON.stringify(out,null,2));
