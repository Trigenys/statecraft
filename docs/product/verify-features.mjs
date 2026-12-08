import fs from "node:fs";
import assert from "node:assert/strict";
function verify(d){
 const m=new Map(d.features.map(f=>[f.id,f]));if(m.size!==d.features.length||new Set(d.features.map(f=>f.title)).size!==m.size)throw Error("duplicate feature");
 const rank={SLICE:0,MVP:1,EXTENSION:2},seen=new Set(),stack=new Set();
 function visit(id){const f=m.get(id);if(!f)throw Error("unknown "+id);if(stack.has(id))throw Error("cycle "+id);if(seen.has(id))return;stack.add(id);for(const k of ["actor","value","realm","priority","source","title"])if(!f[k])throw Error("missing "+k+" "+id);for(const k of ["given","when","then"])if(!f.acceptance[k])throw Error("missing AC "+id);for(const x of f.dependencies){if(!m.has(x)||rank[m.get(x).stage]>rank[f.stage])throw Error("later dependency "+id+" "+x);visit(x)}stack.delete(id);seen.add(id);}
 for(const k of m.keys())visit(k);
 if(d.baselineFR.length!==56||d.nfr.length!==15)throw Error("wrong req count");
 for(const x of d.baselineFR){if(!x.features.length)throw Error("orphan "+x.id);for(const k of x.features)if(!m.get(k)?.baselineFR.includes(x.id))throw Error("bad map");}
 for(const f of d.features)for(const k of f.baselineFR)if(!d.baselineFR.some(x=>x.id===k&&x.features.includes(f.id)))throw Error("reverse map");
 for(const x of d.nfr){if(!x.features.length||x.features.some(k=>!m.has(k)))throw Error("orphan nfr");}
 return {status:"PASS",features:m.size,counts:Object.fromEntries(Object.keys(rank).map(k=>[k,d.features.filter(f=>f.stage===k).length])),realms:Object.fromEntries([...new Set(d.features.map(f=>f.realm))].map(k=>[k,d.features.filter(f=>f.realm===k).length])),baselineFR:{mapped:56,total:56},baselineNFR:{mapped:15,total:15},dependencyEdges:d.features.reduce((n,f)=>n+f.dependencies.length,0),checks:["unique IDs and titles","required acceptance fields","all dependencies resolve","no dependency on later release stage","acyclic delivery prerequisites","FR bidirectional coverage","NFR feature links"],limits:"Structural checks only, no semantic completeness or scope approval."};
}
const d=JSON.parse(fs.readFileSync(new URL("../../features.json",import.meta.url),"utf8"));
const report=verify(d);assert.deepEqual(report,JSON.parse(fs.readFileSync(new URL("./feature-catalogue-checks.json",import.meta.url),"utf8")));console.log(JSON.stringify(report,null,2));
