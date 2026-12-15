// Reuse the qualified research generator directly, not a parallel personality formula.
import {ARCHETYPES,OCEAN,makeOceanProfiles} from "../game-design/p06-lab03/rules.mjs";
import {mkdirSync,writeFileSync} from "node:fs";
import assert from "node:assert/strict";
import {createHash} from "node:crypto";
import {readFileSync} from "node:fs";
const dest=process.argv[2];assert(dest);
const seeds=[42,2026];
const profiles={};
for(const seed of seeds){
  profiles[seed]={};
  for(const type of ARCHETYPES){
    const p=makeOceanProfiles(seed,type).player;
    assert.deepEqual(p,makeOceanProfiles(seed,type).player);
    assert.equal(p.archetype,type);
    assert.deepEqual(Object.keys(p.traits),OCEAN);
    assert(Object.values(p.traits).every(v=>Number.isInteger(v)&&v>=0&&v<=100));
    // Values and short-term state are not chosen through the archetype.
    assert.deepEqual(p.values,{publicService:70,proceduralIntegrity:70});
    profiles[seed][type]={traits:p.traits,coefficients:p.coefficients,model:p.model};
  }
}
assert.equal(ARCHETYPES.length,16);
assert.equal(OCEAN.length,5);
assert.notDeepEqual(profiles[42].INTJ,profiles[2026].INTJ);
const source=new URL("../game-design/p06-lab03/rules.mjs",import.meta.url);
const result={status:"FICTIONAL_RESEARCH_PREVIEW_ONLY",source:"research/game-design/p06-lab03/rules.mjs",source_sha256:createHash("sha256").update(readFileSync(source)).digest("hex"),generator:"makeOceanProfiles",archetypes:ARCHETYPES,axes:OCEAN,seeds,profiles};
mkdirSync(dest,{recursive:true});
writeFileSync(dest+"/profiles.json",JSON.stringify(result,null,2)+"\n");
console.log("STATECRAFT_PROFILE_SOURCE_OK",seeds.length*ARCHETYPES.length);
