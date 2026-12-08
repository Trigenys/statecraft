import fs from "node:fs";
import assert from "node:assert/strict";
function verify(z){
const req=new Set(z.requirements.map(x=>x.id)),feat=new Set(z.requirements.map(x=>x.feature)),tests=new Map(z.tests.map(x=>[x.id,x]));
if(req.size!==z.requirements.length||feat.size!==req.size||tests.size!==req.size)throw Error("duplicates");
for(const x of z.requirements){const t=tests.get(x.test);if(!t||t.feature!==x.feature||t.requirement!==x.id||!x.rules.length||!x.owner||!t.given||!t.when||!t.then||!t.negative)throw Error("trace "+x.id)}
if(z.legacyFR.length!==56||z.legacyFR.some(x=>!x.requirements.length||x.requirements.some(y=>!req.has(y))))throw Error("legacy");
if(z.nfr.length!==18||new Set(z.nfr.map(x=>x.id)).size!==18||z.nfr.some(x=>!x.platform||!x.workload||!x.threshold||!x.method||x.features.some(y=>!feat.has(y))))throw Error("nfr");
const slice=z.requirements.filter(x=>x.stage==="SLICE");const linked=z.verticalSliceGroups.flatMap(x=>x.features);if(linked.length!==slice.length||new Set(linked).size!==slice.length||slice.some(x=>!linked.includes(x.feature)))throw Error("slice");
return {status:"PASS",features:feat.size,requirements:req.size,functionalTestDesigns:tests.size,legacyFR:z.legacyFR.length,nfr:z.nfr.length,nfrTestDesigns:z.nfr.length,sliceFeatures:slice.length,sliceGroups:z.verticalSliceGroups.length,executedProductTests:0,scope:"structural qualification only; test designs not executed; final depth, devices, country and gates remain open"};
}
const load=p=>JSON.parse(fs.readFileSync(new URL(p,import.meta.url),"utf8"));
const report=verify(load("./requirements.json"));assert.deepEqual(report,load("./requirements-checks.json"));console.log(JSON.stringify(report,null,2));
