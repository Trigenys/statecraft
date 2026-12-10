import fs from "node:fs";
import assert from "node:assert/strict";
function verify(m,realms){
const e=new Map(m.entities.map(x=>[x.id,x])),realmIds=new Set(realms.realms.map(x=>x.id)),source=new Set(realms.realms.flatMap(x=>x.owned.map(y=>x.id+"."+y))),mapped=new Set(m.sourceConceptDispositions.map(x=>x.source));
if(e.size!==m.entities.length||mapped.size!==source.size||m.sourceConceptDispositions.length!==source.size||[...source].some(x=>!mapped.has(x)))throw Error("source mapping");
for(const x of m.entities)if(!realmIds.has(x.realm)||!x.identity||!x.definition||!x.attributes.length)throw Error("entity "+x.id);
for(const x of m.sourceConceptDispositions)if(x.target&&!e.has(x.target)||!x.reason||x.disposition==="ENTITY_CANDIDATE"&&e.get(x.target)?.realm!==x.realm)throw Error("disposition "+x.source);
const allowed=new Set(["1","0..1","0..N","1..N","2..N"]),ids=new Set();for(const a of m.associations){if(ids.has(a.id)||!e.has(a.left)||!e.has(a.right)||!allowed.has(a.cardLeft)||!allowed.has(a.cardRight)||!a.role||!a.rule)throw Error("association "+a.id);ids.add(a.id);}
const covered=m.blocks.flatMap(x=>x.realms);if(covered.length!==20||new Set(covered).size!==20||m.entities.some(x=>!covered.includes(x.realm)))throw Error("block coverage");
const counts=Object.fromEntries(m.blocks.map(b=>[b.id,m.entities.filter(x=>b.realms.includes(x.realm)).length]));
return{status:"PASS",sourceConcepts:source.size,sourceDispositions:mapped.size,entityCandidates:e.size,associations:ids.size,ruleCandidates:m.constraints.length,blocks:counts,realmCoverage:covered.length,crossRealmAssociations:m.associations.filter(x=>e.get(x.left).realm!==e.get(x.right).realm).length,dispositionCounts:Object.fromEntries([...new Set(m.sourceConceptDispositions.map(x=>x.disposition))].map(k=>[k,m.sourceConceptDispositions.filter(x=>x.disposition===k).length])),limits:"Structural checks only. Concept count does not equal table count. Semantics, cardinality validity, missing associations and constraints still require cross-domain review."};
}
const load=p=>JSON.parse(fs.readFileSync(new URL(p,import.meta.url),"utf8"));
const report=verify(load("./mcd-model.json"),load("../domain/realms.json"));assert.deepEqual(report,load("./mcd-checks.json"));console.log(JSON.stringify(report,null,2));
