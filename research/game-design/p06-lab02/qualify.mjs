import {initial,draw,options,advance} from "./rules.mjs";
import assert from "node:assert/strict";
import fs from "node:fs";
const html=fs.readFileSync(new URL("./index.html",import.meta.url),"utf8");
const source=fs.readFileSync(new URL("./rules.mjs",import.meta.url),"utf8").replace(/\nexport \{initial,draw,options,advance\};\n$/,"");
assert.ok(html.includes(source),"embedded source differs");
const histories=[["amina","full","repair"],["amina","full","reconsult"],["amina","full","wait"],["amina","phased","inspect"],["amina","phased","listen"],["amina","phased","wait"],["amina","postpone","repair"],["amina","postpone","reconsult"],["amina","postpone","wait"],["marc","full","inspect"],["marc","full","listen"],["marc","full","wait"],["marc","phased","inspect"],["marc","phased","listen"],["marc","phased","wait"],["marc","postpone","repair"],["marc","postpone","reconsult"],["marc","postpone","wait"],["estelle","full","inspect"],["estelle","full","listen"],["estelle","full","wait"],["estelle","phased","inspect"],["estelle","phased","listen"],["estelle","phased","wait"],["estelle","postpone","repair"],["estelle","postpone","reconsult"],["estelle","postpone","wait"],["self","full","repair"],["self","full","reconsult"],["self","full","wait"],["self","phased","inspect"],["self","phased","listen"],["self","phased","wait"],["self","postpone","repair"],["self","postpone","reconsult"],["self","postpone","wait"]];
function qualify(){
 let count=0,replay=0,invalid=0,restricted=0,eligible=0,seedVariants=new Set(),responses=new Set(),memoryVariants=new Set();
 const walk=(s,original,actions)=>{
  if(s.stage===3){
   count++;let t=initial(original,s.seed);for(const a of actions)t=advance(t,a);
   if(JSON.stringify(s)!==JSON.stringify(t))throw Error("replay mismatch");replay++;
   if(s.pending.length!==0||s.day!==730||s.budget+s.spent!==6||!s.endorsement)throw Error("terminal invariant");
   if(s.events.some((e,i)=>i>0&&e.day<s.events[i-1].day))throw Error("chronology");
   responses.add(JSON.stringify(s.endorsement));memoryVariants.add(JSON.stringify(s.memories));seedVariants.add(s.incident);return;
  }
  for(const a of options(s))walk(advance(s,a),original,[...actions,a]);
 };
 for(const h of histories)for(const seed of [0,1,2,3,4,42,99,2026]){
  const s=initial(h,seed);const has=options(s).includes("invite");if(has!==(h[2]==="listen"))throw Error("eligibility");
  if(has)eligible++;else restricted++;
  try{advance(s,"forbidden");throw Error("accepted forbidden")}catch(e){if(e.message!=="invalid choice")throw e;invalid++;}
  walk(s,h,[]);
 }
 const h=["marc","phased","listen"];const h2=["marc","phased","wait"];const run=(h,seed)=>["listen","publish","continue"].reduce((s,a)=>advance(s,a),initial(h,seed));
 const a=run(h,42),b=run(h2,42);
 if(a.endorsement.noor===b.endorsement.noor)throw Error("memory counterfactual");
 return {status:"PASS",priorHistories:histories.length,seeds:8,terminalTraces:count,replayMatches:replay,invalidChoicesRejected:invalid,inviteEligibleStarts:eligible,inviteRestrictedStarts:restricted,incidentTypes:seedVariants.size,distinctNpcResponseTuples:responses.size,distinctMemoryLists:memoryVariants.size,counterfactual:{sameSeed:42,sameActions:["listen","publish","continue"],priorFollowUpA:"listen",priorFollowUpB:"wait",noorA:a.endorsement.noor,noorB:b.endorsement.noor},limitations:"Synthetic game rules only; no calibrated political behavior, no browser/mobile execution, no human test. Fixed scheduled chapters with conditional scene content, not an unrestricted storyteller."};
}
const report=qualify();
const expected=JSON.parse(fs.readFileSync(new URL("./rule-checks.json",import.meta.url),"utf8"));
assert.deepEqual(report,expected);
console.log(JSON.stringify(report,null,2));
