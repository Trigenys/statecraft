function rnd(seed,month,domain){let h=(seed^Math.imul(month+1,0x9e3779b9)^domain)>>>0;h=Math.imul(h^(h>>>16),0x7feb352d)>>>0;h=Math.imul(h^(h>>>15),0x846ca68b)>>>0;return(h^(h>>>16))>>>0;}
function start(seed=42,prior="reference",experiment=false){
 if(!Number.isInteger(seed)||seed<0||seed>4294967295||!["reference","dialogue"].includes(prior))throw Error("invalid start");
 return {seed,prior,experiment,phase:"READY",month:0,budget:3,committed:3,service:2,memories:[{actor:"marc",kind:"report",at:-24},{actor:"noor",kind:"heard",at:-23},{actor:"noor",kind:prior==="reference"?"unanswered":"heard",at:-18},{actor:"marc",kind:"followup-delegated",at:-12},{actor:"player",kind:"review-requested",at:0}],requests:[],events:[],lastScene:{},scene:null,choices:[],ended:false,pendingRepairs:[],causalNodes:[],causalEdges:[],repairAuthority:experiment?2:0};
}
function options(s){if(s.ended||s.phase!=="AWAIT_ACTION")return [];if(!s.scene)return ["wait"];const a=["respond","delegate","defer","decline"];const r=s.requests.find(x=>x.id===s.scene);if(s.experiment&&s.month<12&&s.service<2&&s.budget>=1&&s.repairAuthority>0&&r?.actor==="marc")a.push("repair");return a;}
function causal(s,kind,parents=[],detail={}){
 const id="c"+s.causalNodes.length;
 if(parents.some(p=>!s.causalNodes.some(x=>x.id===p)))throw Error("unknown cause");
 s.causalNodes.push({id,month:s.month,kind,...detail});
 for(const p of new Set(parents))s.causalEdges.push({from:p,to:id});
 return id;
}
function check(s){
 if(s.budget+s.committed!==6||s.budget<0||s.service<0||s.month>12)throw Error("resources");
 if(s.choices.length!==s.month-(s.phase==="AWAIT_ACTION"?1:0)||new Set(s.choices.map(x=>x.month)).size!==s.choices.length)throw Error("phase receipts");
 if(new Set(s.requests.map(x=>x.id)).size!==s.requests.length)throw Error("duplicate request");
 if(s.requests.some(x=>x.created>s.month||x.expires<=s.month))throw Error("stale request");
 if(s.scene&&!s.requests.some(x=>x.id===s.scene))throw Error("scene without fact");
 if(s.events.some((x,i)=>i>0&&x.month<s.events[i-1].month))throw Error("time order");
}
function tick(s){
 if(s.phase!=="READY"||s.ended)throw Error("resolve scene first");
 const n=JSON.parse(JSON.stringify(s));n.month++;n.phase="AWAIT_ACTION";
 const emit=(type,actor,detail)=>n.events.push({month:n.month,type,actor,detail});
 if(n.experiment){for(const p of n.pendingRepairs.filter(p=>p.due===n.month)){const old=n.service;n.service=Math.min(2,n.service+1);causal(n,"repair-delivered",[p.cause],{delta:n.service-old});emit("repair","market","maintenance-delivered");}n.pendingRepairs=n.pendingRepairs.filter(p=>p.due>n.month);}
 for(const r of n.requests.filter(r=>r.expires<=n.month))emit("expired",r.actor,r.kind);
 n.requests=n.requests.filter(r=>r.expires>n.month);
 function request(actor,kind,urgency,parent=null){
  if(n.requests.some(r=>r.actor===actor&&r.kind===kind))return;
  const id=actor+":"+kind+":"+n.month;
  const cause=n.experiment?causal(n,"initiative",parent?[parent]:[],{actor,request:id}):null;
  n.requests.push({id,actor,kind,urgency,created:n.month,expires:n.month+3,...(n.experiment?{cause}:{})});
  emit("initiative",actor,kind);
 }
 // Independent world incidents and NPC agendas: generated before scene selection.
 if(rnd(n.seed,n.month,11)%7===0){const old=n.service;n.service=Math.max(0,n.service-1);emit("world","market","service-disruption");const cause=n.experiment?causal(n,"external-disruption",[],{delta:n.service-old}):null;request("marc","technical-alert",4,cause);}
 if(n.month===1)request("amina","independent-review",3);
 if(rnd(n.seed,n.month,21)%3===0){const heard=n.memories.filter(m=>m.actor==="noor"&&m.kind==="heard").length;const missed=n.memories.filter(m=>m.actor==="noor"&&m.kind==="unanswered").length;request("noor",heard>missed?"committee-invitation":"unresolved-complaint",heard>missed?2:4);}
 if(rnd(n.seed,n.month,31)%4===0)request("marc","technical-report",2);
 if(rnd(n.seed,n.month,41)%4===0)request("estelle","accounts-review",3);
 if(rnd(n.seed,n.month,51)%5===0)request("amina","mediation",2);
 // Director only selects an existing fact, with actor cooldown and finite request lifetime.
 const eligible=n.requests.filter(r=>n.month-(n.lastScene[r.actor]??-99)>=2);
 eligible.sort((a,b)=>(b.urgency*4+(n.month-b.created))-(a.urgency*4+(n.month-a.created))||((rnd(n.seed,n.month,100+a.actor.charCodeAt(0))%100)-(rnd(n.seed,n.month,100+b.actor.charCodeAt(0))%100))||(a.id<b.id?-1:a.id>b.id?1:0));
 if(eligible.length){const r=eligible[0];n.scene=r.id;n.lastScene[r.actor]=n.month;emit("scene",r.actor,r.kind);}
 else emit("quiet","world","no eligible scene");
 check(n);return n;
}
function act(s,action){
 if(!options(s).includes(action)||s.month===0)throw Error("invalid action");
 const n=JSON.parse(JSON.stringify(s));const r=n.requests.find(x=>x.id===n.scene);
 n.choices.push({month:n.month,scene:n.scene,action});
 if(r){
  if(action==="repair"){n.budget--;n.committed++;n.repairAuthority--;const cause=causal(n,"repair-authorized",[r.cause],{cost:1,authority:"fictional-preauthorization"});const scheduled=causal(n,"repair-scheduled",[cause],{due:n.month+1});n.pendingRepairs.push({due:n.month+1,cause:scheduled});}
  const kind=action==="repair"?"maintenance-authorized":action==="respond"?"heard":action==="defer"?"unanswered":action==="delegate"?"delegated":"declined";
  n.memories.push({actor:r.actor,kind,at:n.month,ref:r.id});
  n.events.push({month:n.month,type:"decision",actor:r.actor,detail:action+":"+r.kind});
  if(action!=="defer")n.requests=n.requests.filter(x=>x.id!==r.id);
 }
 n.scene=null;n.phase=n.month===12?"ENDED":"READY";if(n.month===12)n.ended=true;
 check(n);return n;
}
export {rnd,start,options,check,tick,act};
