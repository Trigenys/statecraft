function initial(history,seed){
 if(!Number.isInteger(seed)||seed<0||seed>4294967295||!Array.isArray(history)||history.length!==3)throw Error("invalid start");
 const [r,p,f]=history;
 if(!["amina","marc","estelle","self"].includes(r)||!["full","phased","postpone"].includes(p))throw Error("invalid history");
 const votes=p==="postpone"?[]:[p==="phased"||["amina","marc"].includes(r),p==="phased"||["marc","estelle"].includes(r),p==="phased"||r==="estelle"];
 const adopted=votes.filter(Boolean).length>=2;
 if(!(adopted?["inspect","listen","wait"]:["repair","reconsult","wait"]).includes(f))throw Error("invalid followup");
 const spent=(adopted?(p==="full"?5:3):0)+(f==="repair"?1:0);
 const service=adopted?(p==="full"?4:2)+(f==="inspect"?1:0):f==="repair"?1:0;
 const trust=f==="listen"?2:f==="reconsult"?1:f==="wait"?-1:0;
 const memories=[{actor:r==="self"?"player":r,kind:"report",day:0,ref:"L1-01"},{actor:"noor",kind:f==="listen"?"heard":f==="reconsult"?"reconsulted":f==="wait"?"unanswered":"action-observed",day:30,ref:"L1-03"},{actor:"estelle",kind:adopted?"budget-committed":"no-appropriation",day:30,ref:"L1-02"}];
 return {seed,history:[...history],day:30,stage:0,budget:6-spent,spent,service,trust,adopted,memories,events:[{day:30,kind:"lab01",text:"Premier mandat : "+(adopted?"projet adopté":"aucun projet adopté")}],pending:[],known:[],choices:[],incident:null,endorsement:null};
}
function draw(seed,domain){
 let h=(seed^domain)>>>0;
 h=Math.imul(h^(h>>>16),0x7feb352d)>>>0;h=Math.imul(h^(h>>>15),0x846ca68b)>>>0;return (h^(h>>>16))>>>0;
}
function options(s){
 if(s.stage===0)return ["listen","audit","defer",...(s.memories.some(m=>m.actor==="noor"&&m.kind==="heard")?["invite"]:[])];
 if(s.stage===1)return ["publish","delegate","request"];
 if(s.stage===2)return ["continue","stepback","review"];
 return [];
}
function advance(s,a){
 if(!options(s).includes(a))throw Error("invalid choice");
 const n=JSON.parse(JSON.stringify(s));n.choices.push(a);
 function event(day,kind,text){n.events.push({day,kind,text});}
 function remember(actor,kind,day,ref){n.memories.push({actor,kind,day,ref});}
 if(n.stage===0){
  n.day=180;
  const incidents=["water","delivery","petition"];
  n.incident=incidents[draw(n.seed,0x1142)%3];
  event(180,"incident",({water:"Une fuite d'eau perturbe les étals.",delivery:"Le fournisseur annonce un retard.",petition:"Une pétition demande un nouvel accès au marché."})[n.incident]);
  if(a==="invite"||a==="listen"){remember("noor","heard",180,"L2-01");n.trust++;n.known.push("Noor témoigne : des commerçants craignent une fermeture prolongée.");}
  if(a==="audit"){remember("marc","audit-requested",180,"L2-01");n.known.push("Marc : le diagnostic doit distinguer les défauts et les retards.");}
  if(a==="defer"){remember("noor","unanswered",180,"L2-01");n.trust--;}
  n.pending.push({due:360,kind:"review",ref:"L2-01"});event(180,"decision","Décision : "+a);n.stage=1;
 }else if(n.stage===1){
  n.day=360;
  const due=n.pending.filter(e=>e.due<=n.day);n.pending=n.pending.filter(e=>e.due>n.day);
  for(const e of due){if(e.kind==="review"){
   const loss=n.incident==="water"?2:n.incident==="delivery"?1:0;
   n.service=Math.max(0,n.service-loss);event(n.day,"review","Bilan technique : service "+n.service+".");
  }}
  if(a==="publish"){remember("estelle","report-shared",360,"L2-02");n.known.push("Estelle : les comptes ont été rendus accessibles.");}
  if(a==="delegate"){remember("marc","followup-delegated",360,"L2-02");n.known.push("Marc accepte une mission de suivi, sans crédit supplémentaire.");}
  if(a==="request"){remember("estelle","new-credit-requested",360,"L2-02");n.known.push("Estelle demande un nouveau vote avant toute dépense supplémentaire.");}
  n.pending.push({due:730,kind:"endorsement",ref:"L2-02"});event(360,"decision","Décision : "+a);n.stage=2;
 }else{
  n.day=730;
  const due=n.pending.filter(e=>e.due<=n.day);n.pending=n.pending.filter(e=>e.due>n.day);
  for(const e of due)if(e.kind==="endorsement"){
   const heard=n.memories.filter(m=>m.actor==="noor"&&m.kind==="heard").length;
   const ignored=n.memories.filter(m=>m.actor==="noor"&&m.kind==="unanswered").length;
   const published=n.memories.some(m=>m.actor==="estelle"&&m.kind==="report-shared");
   const delegated=n.memories.some(m=>m.actor==="marc"&&m.kind==="followup-delegated");
   const noise=draw(n.seed,0x73c1)%3;
   n.endorsement={noor:heard>ignored?"dialogue":"réserve",marc:delegated||n.memories.some(m=>m.actor==="marc"&&m.kind==="report")?"coopération":"attente",estelle:published?"confiance procédurale":"demande de preuves",opportunity:noise===0?"commission":noise===1?"médiation":"nouvelle consultation"};
   event(730,"npc-response","Noor : "+n.endorsement.noor+" ; Marc : "+n.endorsement.marc+" ; Estelle : "+n.endorsement.estelle+".");
   event(730,"opportunity","Une "+n.endorsement.opportunity+" devient possible.");
  }
  event(730,"career",({continue:"Vous poursuivez votre mandat.",stepback:"Vous choisissez de prendre du recul sans perdre votre historique.",review:"Vous demandez une évaluation contradictoire du projet."})[a]);n.stage=3;
 }
 if(n.budget<0||n.budget+n.spent!==6||n.pending.some(e=>e.due<=n.day))throw Error("invariant");
 return n;
}
export {initial,draw,options,advance};
