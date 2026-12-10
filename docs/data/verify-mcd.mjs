import fs from "node:fs";
import assert from "node:assert/strict";
const load=p=>JSON.parse(fs.readFileSync(new URL(p,import.meta.url),"utf8"));
const m=load("./mcd-model.json"),r=load("../domain/realms.json"),p=load("./mcd-checks.json");
const e=new Map(m.entities.map(x=>[x.id,x])),s=new Set(r.realms.flatMap(x=>x.owned.map(y=>x.id+"."+y))),a=new Set(m.associations.map(x=>x.id)),connected=new Set(m.associations.flatMap(x=>[x.left,x.right])),valid=new Set(["1","0..1","0..N","1..N","2..N"]);
assert.equal(e.size,m.entities.length);assert.equal(a.size,m.associations.length);assert.equal(new Set(m.sourceConceptDispositions.map(x=>x.source)).size,s.size);assert.ok(m.sourceConceptDispositions.every(x=>s.has(x.source)&&(!x.target||e.has(x.target))));assert.ok(m.associations.every(x=>e.has(x.left)&&e.has(x.right)&&valid.has(x.cardLeft)&&valid.has(x.cardRight)&&(!x.derivedVia||e.has(x.derivedVia))));assert.ok(m.entities.every(x=>connected.has(x.id)));assert.equal(p.entityCandidates,e.size);assert.equal(p.associations,a.size);assert.equal(p.ruleCandidates,m.constraints.length);assert.equal(p.sourceDispositions,s.size);console.log(JSON.stringify(p,null,2));
