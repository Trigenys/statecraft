function rnd(seed,month,domain){let h=(seed^Math.imul(month+1,0x9e3779b9)^domain)>>>0;h=Math.imul(h^(h>>>16),0x7feb352d)>>>0;h=Math.imul(h^(h>>>15),0x846ca68b)>>>0;return(h^(h>>>16))>>>0;}

const PERSON_RULE="CA-PERSONALITY-LAB-v1";
const ACTORS=["amina","marc","estelle","noor","player"];
const TRAITS=["caution","empathy","assertiveness","openness"];
function clamp(x){return Math.max(0,Math.min(100,x));}
function makeProfiles(){
 const initial={amina:[40,80,60,78],marc:[70,50,45,65],estelle:[85,42,55,35],noor:[45,75,72,60],player:[50,50,50,50]};
 return Object.fromEntries(ACTORS.map(id=>[id,{traits:Object.fromEntries(TRAITS.map((k,i)=>[k,initial[id][i]])),stress:20,cooperation:50,evidence:Object.fromEntries(TRAITS.map(k=>[k,0])),lastExperienceMonth:0,lastTraitMonth:0,experienceCount:0,values:{publicService:70,proceduralIntegrity:70},seen:[],history:[]}]));
}

const ARCHETYPES=["INTJ","INTP","ENTJ","ENTP","INFJ","INFP","ENFJ","ENFP","ISTJ","ISFJ","ESTJ","ESFJ","ISTP","ISFP","ESTP","ESFP"];
const PLASTIC_RULE="CA-PLASTICITY-LAB-v2";

const OCEAN=["openness","conscientiousness","extraversion","agreeableness","neuroticism"];
const OCEAN_RULE="CA-OCEAN-LAB-v3";

const COMPLETE_RULE="CA-OCEAN-LAB-v4";
const VALUE_KEYS=["publicService","proceduralIntegrity"];
const CONFIGS={restrained:{base:8,wait:13,noise:3},balanced:{base:11,wait:12,noise:4},active:{base:13,wait:10,noise:4},moderate:{base:10,wait:12,noise:4},variable:{base:11,wait:13,noise:5}};
function completeMode(s){return s.experiment==="ocean-v4";}
function makeCompleteProfiles(seed,playerType){
 const p=makeOceanProfiles(seed,playerType);
 for(const id of ACTORS){p[id].valueEvidence={publicService:0,proceduralIntegrity:0};p[id].valueCarry={publicService:0,proceduralIntegrity:0};p[id].valueLastCause=null;}
 return p;
}
function valueAppraisal(s,id,event){
 const p=s.profiles[id];
 // NPC priorities, not objective morals or political ideology. Only actual observed service outcomes and procedure experiences.
 if(id==="player")return;
 const delta=event==="service-strain"?{publicService:2,proceduralIntegrity:0}:event==="service-recovery"?{publicService:1,proceduralIntegrity:0}:event==="heard"?{publicService:0,proceduralIntegrity:1}:event==="declined"||event==="unanswered"?{publicService:0,proceduralIntegrity:p.traits.conscientiousness>=55?2:-1}:{publicService:0,proceduralIntegrity:0};
 for(const k of VALUE_KEYS)p.valueEvidence[k]=Math.max(-12,Math.min(12,p.valueEvidence[k]+delta[k]));
}
function closeValues(s,id,p){
 if(id==="player")return;
 const changes={};for(const k of VALUE_KEYS){
  const e=p.valueEvidence[k];p.valueCarry[k]+=Math.trunc(e*(100-p.coefficients.inertia)*(e>=0?95-p.values[k]:p.values[k]-5)/100);
  if(Math.abs(p.valueCarry[k])>=400){const old=p.values[k],step=Math.sign(p.valueCarry[k]);p.values[k]=Math.max(5,Math.min(95,old+step));p.valueCarry[k]-=step*400;if(p.values[k]!==old)changes[k]=p.values[k]-old;}
  if((p.values[k]===95&&p.valueCarry[k]>0)||(p.values[k]===5&&p.valueCarry[k]<0))p.valueCarry[k]=0;
  p.valueEvidence[k]=Math.trunc(e*0.8);
 }
 if(Object.keys(changes).length){const parents=[p.lastPersonalCause,p.valueLastCause].filter(Boolean);if(!parents.length)throw Error("value revision without cause");p.valueLastCause=causal(s,"priority-revision",parents,{actor:id,changes,rule:COMPLETE_RULE});}
}
function selectPlayerPriority(s,stance,source){
 if(stance==="unchanged")return;
 const p=s.profiles.player,k=stance.startsWith("service")?"publicService":"proceduralIntegrity",step=stance.endsWith("+")?1:-1;
 const before=p.values[k];p.values[k]=Math.max(5,Math.min(95,before+step));
 if(before!==p.values[k])p.valueLastCause=causal(s,"player-priority-choice",[source,...(p.valueLastCause?[p.valueLastCause]:[])],{actor:"player",dimension:k,before,after:p.values[k],rule:COMPLETE_RULE});
}
const STANCES=["unchanged","service+","service-","procedure+","procedure-"];
const ROLE_CANDIDATES={
 noor:[{kind:"trade-pressure",weights:{extraversion:2,neuroticism:1,agreeableness:-1},priority:"publicService",coop:-1,urgency:4,need:"strain"},{kind:"mutual-aid",weights:{agreeableness:2,openness:1},priority:"publicService",coop:1,urgency:3,need:"strain"},{kind:"recovery-dialogue",weights:{openness:2,agreeableness:1},priority:"publicService",coop:1,urgency:2,need:"recovery"}],
 amina:[{kind:"service-hearing",weights:{conscientiousness:2,extraversion:1},priority:"proceduralIntegrity",coop:-1,urgency:3,need:"strain"},{kind:"mediation",weights:{agreeableness:2,openness:1},priority:"publicService",coop:1,urgency:2,need:"strain"},{kind:"independent-review",weights:{conscientiousness:2,openness:1},priority:"proceduralIntegrity",coop:0,urgency:3,need:"initial"}],
 marc:[{kind:"technical-alert",weights:{conscientiousness:2,neuroticism:1},priority:"publicService",coop:0,urgency:4,need:"defect"},{kind:"technical-report",weights:{conscientiousness:2,openness:1},priority:"proceduralIntegrity",coop:0,urgency:2,need:"always"}],
 estelle:[{kind:"budget-pressure",weights:{conscientiousness:2,neuroticism:1},priority:"proceduralIntegrity",coop:-1,urgency:4,need:"budget"},{kind:"accounts-review",weights:{conscientiousness:2,openness:1},priority:"proceduralIntegrity",coop:0,urgency:3,need:"always"}]
};
function roleOptions(s,id,oldPressure){
 const allowed={strain:s.pressureBand==="strained",recovery:s.service===2&&oldPressure>=2&&s.pressure<oldPressure,initial:s.month===1,defect:s.service<2,budget:s.budget<=1&&!!s.lastBudgetCause,always:true};
 return ROLE_CANDIDATES[id].filter(c=>allowed[c.need]&&!s.requests.some(r=>r.actor===id&&r.kind===c.kind));
}
function rolePick(s,id,candidates){
 const p=s.profiles[id],cfg=CONFIGS[s.configuration],ix=ACTORS.indexOf(id);
 const scores=candidates.map((c,i)=>({kind:c.kind,urgency:c.urgency,score:cfg.base+Math.trunc(Object.entries(c.weights).reduce((sum,[k,w])=>sum+(p.traits[k]-50)*w,0)/20)+Math.trunc((p.values[c.priority]-50)/10)+Math.trunc((p.cooperation-50)*c.coop/15)+Math.trunc((p.coefficients.adaptability-50)*c.coop/20)-Math.trunc(p.stress/25)+rnd(s.seed,s.month,2400+ix*31+ROLE_CANDIDATES[id].findIndex(x=>x.kind===c.kind))%(cfg.noise*2+1)-cfg.noise}));
 scores.push({kind:null,urgency:0,score:cfg.wait+Math.trunc(p.stress/25)});
 scores.sort((a,b)=>b.score-a.score||(a.kind===null?-1:b.kind===null?1:a.kind<b.kind?-1:1));
 return {chosen:scores[0],scores};
}
function encodeSave(s){
 if(!completeMode(s))throw Error("unsupported save mode");
 check(s);
 return JSON.stringify({version:1,rule:COMPLETE_RULE,seed:s.seed,prior:s.prior,playerType:s.profiles.player.archetype,configuration:s.configuration,phase:s.phase,commands:s.choices.map(x=>({...x}))});
}
function decodeSave(raw){
 if(typeof raw!=="string"||raw.length>20000)throw Error("invalid save size");
 const e=JSON.parse(raw);
 if(!e||e.version!==1||e.rule!==COMPLETE_RULE||!Number.isInteger(e.seed)||e.seed<0||e.seed>4294967295||!["reference","dialogue"].includes(e.prior)||!ARCHETYPES.includes(e.playerType)||!Object.hasOwn(CONFIGS,e.configuration)||!Array.isArray(e.commands)||e.commands.length>12||!["READY","AWAIT_ACTION","ENDED"].includes(e.phase))throw Error("invalid save envelope");
 let s=start(e.seed,e.prior,"ocean-v4",e.playerType,e.configuration);
 for(const c of e.commands){if(!c||!STANCES.includes(c.stance)||typeof c.action!=="string"||!Number.isInteger(c.month))throw Error("invalid saved command");s=tick(s);if(c.month!==s.month||c.scene!==s.scene)throw Error("save receipt mismatch");s=act(s,c.action,c.stance);}
 if(e.phase==="AWAIT_ACTION")s=tick(s);
 if(s.phase!==e.phase)throw Error("save phase mismatch");
 check(s);return s;
}

function oceanMode(s){return s.experiment==="ocean"||completeMode(s);}
function axes(p){return p.model==="OCEAN"?OCEAN:TRAITS;}
function makeOceanProfiles(seed,playerType){
 const profiles=makePlasticProfiles(seed,playerType);
 for(let i=0;i<ACTORS.length;i++){
  const p=profiles[ACTORS[i]],t=p.archetype;
  // Fictional presets only: no psychometric crosswalk. N is independent of the four letters.
  const a=[t[1]==="N"?62:38,t[3]==="J"?62:38,t[0]==="E"?62:38,t[2]==="F"?58:42,50];
  p.model="OCEAN";
  p.traits=Object.fromEntries(OCEAN.map((k,j)=>[k,a[j]+rnd(seed,0,1800+i*19+j)%25-12]));
  p.evidence=Object.fromEntries(OCEAN.map(k=>[k,0]));p.residual=Object.fromEntries(OCEAN.map(k=>[k,0]));
  // Individual rate has wide variation and only a small fictional preset offset.
  p.coefficients.plasticity=Math.max(20,Math.min(85,52+(t[3]==="P"?3:-3)+rnd(seed,0,1900+i*19)%45-22));
 }
 return profiles;
}
function oceanAppraisal(t,event,actor){
 const delta=Object.fromEntries(OCEAN.map(k=>[k,0]));let stress=0,cooperation=0;
 const {openness:o,conscientiousness:c,extraversion:e,agreeableness:a,neuroticism:n}=t;
 if(event==="service-strain"){
  stress=4+Math.floor(n/15);cooperation=a>=60?1:-2;
  delta.openness=o>=60?1:-1;delta.conscientiousness=c>=50?2:1;
  delta.extraversion=e>=60?1:0;delta.agreeableness=a>=60?1:-1;delta.neuroticism=2;
 }else if(event==="service-recovery"){
  stress=-8;cooperation=3;delta.openness=2;delta.conscientiousness=1;delta.agreeableness=1;delta.neuroticism=-2;
 }else if(event==="heard"){
  stress=-4;cooperation=3;delta.openness=1;delta.extraversion=1;delta.agreeableness=2;delta.neuroticism=-1;
 }else if(event==="unanswered"||event==="declined"){
  // A decision maker and a recipient do not experience the same act identically.
  stress=actor==="player"?2:5+Math.floor(n/25);cooperation=-2;
  delta.openness=-1;delta.agreeableness=-1;delta.neuroticism=1;
  delta.extraversion=actor==="player"?0:e>=60?1:-1;
 }else if(event==="delegated"){
  stress=-2;cooperation=1;delta.conscientiousness=2;delta.extraversion=1;
 }else if(event==="maintenance-authorized"){
  stress=-3;cooperation=2;delta.conscientiousness=2;delta.neuroticism=-1;
 }else throw Error("unknown OCEAN appraisal");
 return {delta,stress,cooperation};
}
function oceanUtility(p,c){
 const t=p.traits;
 const weights=c.kind==="trade-pressure"?{extraversion:2,agreeableness:-1,neuroticism:1,conscientiousness:1}:c.kind==="mutual-aid"?{agreeableness:2,openness:1,extraversion:1,conscientiousness:1,neuroticism:-1}:{};
 return Math.trunc(Object.entries(weights).reduce((sum,[k,w])=>sum+(t[k]-50)*w,0)/20);
}

function plasticMode(s){return s.experiment==="plasticity"||oceanMode(s);}
function configureProfile(p,type,seed,actor){
 const ix=ARCHETYPES.indexOf(type);if(ix<0)throw Error("unknown fictional archetype");
 const jitter=(k,span)=>rnd(seed,0,800+actor*17+k)%(2*span+1)-span;
 // Fictional presets, not measured MBTI correlations. The rates are deliberately overlapping.
 const anchor={caution:type[3]==="J"?62:38,empathy:type[2]==="F"?62:38,assertiveness:type[0]==="E"?62:38,openness:type[1]==="N"?62:38};
 p.traits=Object.fromEntries(TRAITS.map((k,i)=>[k,anchor[k]+jitter(i,12)]));
 p.archetype=type;p.coefficients={
  plasticity:Math.max(20,Math.min(85,30+((ix*11)%41)+jitter(4,14))),
  sensitivity:50+jitter(5,20),resilience:50+jitter(6,20),persistence:65+jitter(7,15),inertia:50+jitter(8,20),adaptability:50+jitter(9,20)
 };
 p.residual=Object.fromEntries(TRAITS.map(k=>[k,0]));p.plasticEvidence=0;p.lastPersonalCause=null;
 return p;
}
function makePlasticProfiles(seed,playerType){
 const p=makeProfiles();const types=["ENFJ","ISTP","ISTJ","ENFP",playerType];
 for(let i=0;i<ACTORS.length;i++)configureProfile(p[ACTORS[i]],types[i],seed,i);
 return p;
}
function plasticAppraisal(p,event,delta,stress,cooperation){
 const c=p.coefficients;
 const scaledStress=Math.trunc(stress*(50+c.sensitivity)/100);
 const soft=(x,d)=>Math.trunc(d*(d>=0?100-x:x)/50);
 p.stress=clamp(p.stress+soft(p.stress,scaledStress));
 p.cooperation=clamp(p.cooperation+soft(p.cooperation,cooperation));
 for(const k of axes(p))p.evidence[k]=Math.max(-1200,Math.min(1200,p.evidence[k]+delta[k]*(50+c.sensitivity)));
 const signal=event==="service-recovery"||event==="heard"?2:event==="service-strain"||event==="declined"||event==="unanswered"?-1:0;
 p.plasticEvidence=Math.max(-12,Math.min(12,p.plasticEvidence+signal));
}
function closePlasticMonth(s,id,p){
 const c=p.coefficients,priorRate=c.plasticity;
 p.stress=Math.max(0,p.stress-(1+Math.floor(c.resilience/20)));
 const parents=[...(p.lastPersonalCause?[p.lastPersonalCause]:[]),...p.history.filter(h=>h.month===s.month).map(h=>h.appraisal)];
 const changes={};
 for(const k of axes(p)){
  const e=p.evidence[k],headroom=e>=0?Math.max(0,95-p.traits[k]):Math.max(0,p.traits[k]-5);
  const rate=Math.trunc(c.plasticity*(100-c.inertia/2)/100);
  const drive=Math.trunc(e*rate*headroom/10000);
  p.residual[k]+=drive;
  const step=Math.max(-2,Math.min(2,Math.trunc(p.residual[k]/100)));
  if(step){const old=p.traits[k];p.traits[k]=Math.max(5,Math.min(95,old+step));p.residual[k]-=step*100;if(old!==p.traits[k])changes[k]=p.traits[k]-old;}
  if((p.traits[k]===95&&p.residual[k]>0)||(p.traits[k]===5&&p.residual[k]<0))p.residual[k]=0;
  p.evidence[k]=Math.trunc(e*c.persistence/100);
 }
 if(Math.abs(p.plasticEvidence)>=4){c.plasticity=Math.max(20,Math.min(85,c.plasticity+Math.sign(p.plasticEvidence)));p.plasticEvidence-=4*Math.sign(p.plasticEvidence);}
 else if(p.lastExperienceMonth!==s.month)p.plasticEvidence-=Math.sign(p.plasticEvidence);
 if(parents.length&&(p.lastExperienceMonth===s.month||Object.keys(changes).length||priorRate!==c.plasticity||axes(p).some(k=>p.evidence[k]!==0||p.residual[k]!==0)))
  p.lastPersonalCause=causal(s,"plasticity-state",parents,{actor:id,changes,plasticityBefore:priorRate,plasticityAfter:c.plasticity,evidence:{...p.evidence},residual:{...p.residual},rule:completeMode(s)?COMPLETE_RULE:oceanMode(s)?OCEAN_RULE:PLASTIC_RULE});
}

function personalityMode(s){return s.experiment==="personality"||plasticMode(s);}
function feedbackMode(s){return s.experiment==="feedback"||personalityMode(s);}
function observePerson(s,id,event,source,access){
 if(!personalityMode(s)||!ACTORS.includes(id)||!source||!s.causalNodes.some(x=>x.id===source))throw Error("invalid personality observation");
 if(!(access==="public"||access==="private:"+id))return false;
 const p=s.profiles[id],rule=completeMode(s)?COMPLETE_RULE:oceanMode(s)?OCEAN_RULE:plasticMode(s)?PLASTIC_RULE:PERSON_RULE,key=source+":"+id+":"+rule;
 if(p.seen.includes(key))return false;
 const t=p.traits;let delta={caution:0,empathy:0,assertiveness:0,openness:0},stress=0,cooperation=0;
 // Same observation, distinct appraisal based on fictional traits. No clinical model.
 if(oceanMode(s)){({delta,stress,cooperation}=oceanAppraisal(t,event,id));}
 else if(event==="service-strain"){
  stress=t.caution>=65?8:4;delta.caution=t.caution>=65?2:0;delta.empathy=t.empathy>=65?2:0;
  delta.assertiveness=t.assertiveness>=60?2:0;cooperation=t.openness>=65?1:-2;
 }else if(event==="service-recovery"){
  stress=-9;delta.caution=-2;delta.openness=2;cooperation=3;
 }else if(event==="heard"){
  stress=-5;delta.openness=2;delta.empathy=1;cooperation=3;
 }else if(event==="unanswered"||event==="declined"){
  stress=event==="declined"?7:4;delta.caution=2;delta.assertiveness=t.assertiveness>=60?2:-1;delta.openness=-2;cooperation=-2;
 }else if(event==="delegated"){
  stress=-2;delta.assertiveness=1;cooperation=1;
 }else if(event==="maintenance-authorized"){
  stress=-3;delta.caution=1;delta.assertiveness=1;cooperation=2;
 }else throw Error("unknown appraisal");
 p.seen.push(key);p.experienceCount++;p.lastExperienceMonth=s.month;if(plasticMode(s))plasticAppraisal(p,event,delta,stress,cooperation);else{p.stress=clamp(p.stress+stress);p.cooperation=clamp(p.cooperation+cooperation);
 for(const k of TRAITS)p.evidence[k]=Math.max(-12,Math.min(12,p.evidence[k]+delta[k]));}
 const obs=causal(s,"person-observation",[source],{actor:id,event,access,rule});
 const appraisal=causal(s,"person-appraisal",[obs],{actor:id,event,stress,cooperation,delta,rule});
 p.history.push({month:s.month,event,source,appraisal,delta,stress,cooperation});if(completeMode(s))valueAppraisal(s,id,event);
 return true;
}
function closePersonalMonth(s){
 if(!personalityMode(s))return;
 for(const id of ACTORS){
  const p=s.profiles[id];if(p.lastTraitMonth===s.month)throw Error("duplicate personality close");p.lastTraitMonth=s.month;
  if(plasticMode(s)){closePlasticMonth(s,id,p);if(completeMode(s))closeValues(s,id,p);continue;}
  p.stress=Math.max(0,p.stress-3);
  const changes={};for(const k of TRAITS){const e=p.evidence[k];if(Math.abs(e)>=4){const old=p.traits[k];p.traits[k]=clamp(old+Math.sign(e));p.evidence[k]-=4*Math.sign(e);if(p.traits[k]!==old)changes[k]=p.traits[k]-old;}else if(p.lastExperienceMonth!==s.month)p.evidence[k]=e-Math.sign(e);}
  if(Object.keys(changes).length){const parents=p.history.filter(h=>h.month<=s.month&&h.month>=s.month-5).map(h=>h.appraisal);causal(s,"trait-revision",parents,{actor:id,changes,rule:PERSON_RULE});}
 }
}
function selectPersonalInitiative(s,id,candidates,drawDomain){
 const p=s.profiles[id],t=p.traits;
 const scores=candidates.map(c=>({kind:c.kind,score:c.base+(oceanMode(s)?oceanUtility(p,c):Math.trunc((t[c.trait]-50)/5))+Math.trunc((p.cooperation-50)*c.coop/10)+Math.trunc(p.stress*c.stress/10)+(plasticMode(s)?Math.trunc((p.coefficients.adaptability-50)*c.coop/10):0)+(rnd(s.seed,s.month,drawDomain+c.offset)%9)-4,urgency:c.urgency}));
 // No-op competes with the initiatives. Legal/role eligibility still lives outside this selector.
 scores.push({kind:null,score:10+Math.trunc(p.stress/12),urgency:0});
 scores.sort((a,b)=>b.score-a.score||(String(a.kind)<String(b.kind)?-1:1));
 return scores[0];
}

function start(seed=42,prior="reference",experiment=false,playerType="INTJ",configuration="moderate"){
 if(!Number.isInteger(seed)||seed<0||seed>4294967295||!["reference","dialogue"].includes(prior))throw Error("invalid start");
 if(experiment==="ocean-v4"&&!Object.hasOwn(CONFIGS,configuration))throw Error("invalid configuration");
 return {seed,prior,experiment,...(experiment==="ocean-v4"?{configuration,agendaCounts:{}}:{}),...((experiment==="feedback"||experiment==="personality"||experiment==="plasticity"||experiment==="ocean"||experiment==="ocean-v4")?{marketActivity:6,pressure:0,pressureBand:"normal",lastServiceCause:null,lastBudgetCause:null,lastPressureCause:null,publicReports:[]}:{}),...(experiment==="personality"?{profiles:makeProfiles()}:experiment==="plasticity"?{profiles:makePlasticProfiles(seed,playerType)}:experiment==="ocean"?{profiles:makeOceanProfiles(seed,playerType)}:experiment==="ocean-v4"?{profiles:makeCompleteProfiles(seed,playerType)}:{}),phase:"READY",month:0,budget:3,committed:3,service:2,memories:[{actor:"marc",kind:"report",at:-24},{actor:"noor",kind:"heard",at:-23},{actor:"noor",kind:prior==="reference"?"unanswered":"heard",at:-18},{actor:"marc",kind:"followup-delegated",at:-12},{actor:"player",kind:"review-requested",at:0}],requests:[],events:[],lastScene:{},scene:null,choices:[],ended:false,pendingRepairs:[],causalNodes:[],causalEdges:[],repairAuthority:experiment?2:0};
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
 if(feedbackMode(s)&&(!Number.isInteger(s.pressure)||s.pressure<0||s.pressure>6||s.marketActivity!==2+2*s.service||s.publicReports.length!==s.month))throw Error("feedback invariant");
 if(personalityMode(s)){for(const id of ACTORS){const p=s.profiles[id];if(axes(p).some(k=>!Number.isInteger(p.traits[k])||p.traits[k]<0||p.traits[k]>100)||p.stress<0||p.stress>100||p.cooperation<0||p.cooperation>100||p.seen.length!==new Set(p.seen).size||p.lastTraitMonth!==s.choices.length)throw Error("personality invariant");}}
 if(plasticMode(s)){for(const p of Object.values(s.profiles)){if(!ARCHETYPES.includes(p.archetype)||Object.values(p.coefficients).some(v=>!Number.isInteger(v)||v<0||v>100)||p.coefficients.plasticity<20||p.coefficients.plasticity>85||axes(p).some(k=>p.traits[k]<5||p.traits[k]>95||Math.abs(p.evidence[k])>1200))throw Error("plasticity invariant");}}
 if(completeMode(s)){for(const p of Object.values(s.profiles)){if(VALUE_KEYS.some(k=>!Number.isInteger(p.values[k])||p.values[k]<5||p.values[k]>95||Math.abs(p.valueEvidence[k])>12))throw Error("priority invariant");}}
 if(new Set(s.requests.map(x=>x.id)).size!==s.requests.length)throw Error("duplicate request");
 if(s.requests.some(x=>x.created>s.month||x.expires<=s.month))throw Error("stale request");
 if(s.scene&&!s.requests.some(x=>x.id===s.scene))throw Error("scene without fact");
 if(s.events.some((x,i)=>i>0&&x.month<s.events[i-1].month))throw Error("time order");
}
function tick(s){
 if(s.phase!=="READY"||s.ended)throw Error("resolve scene first");
 const n=JSON.parse(JSON.stringify(s));n.month++;n.phase="AWAIT_ACTION";
 const emit=(type,actor,detail)=>n.events.push({month:n.month,type,actor,detail});
 if(n.experiment){for(const p of n.pendingRepairs.filter(p=>p.due===n.month)){const old=n.service;n.service=Math.min(2,n.service+1);const receipt=causal(n,"repair-delivered",[p.cause],{delta:n.service-old});if(feedbackMode(n)&&n.service!==old)n.lastServiceCause=receipt;emit("repair","market","maintenance-delivered");}n.pendingRepairs=n.pendingRepairs.filter(p=>p.due>n.month);}
 for(const r of n.requests.filter(r=>r.expires<=n.month))emit("expired",r.actor,r.kind);
 n.requests=n.requests.filter(r=>r.expires>n.month);
 function request(actor,kind,urgency,parent=null){
  if(n.requests.some(r=>r.actor===actor&&r.kind===kind))return;
  const id=actor+":"+kind+":"+n.month;
  const cause=n.experiment?causal(n,"initiative",Array.isArray(parent)?parent:parent?[parent]:[],{actor,request:id}):null;
  n.requests.push({id,actor,kind,urgency,created:n.month,expires:n.month+3,...(n.experiment?{cause}:{})});
  emit("initiative",actor,kind);
 }
 // Independent world incidents and NPC agendas: generated before scene selection.
 if(rnd(n.seed,n.month,11)%7===0){const old=n.service;n.service=Math.max(0,n.service-1);emit("world","market","service-disruption");const cause=n.experiment?causal(n,"external-disruption",[],{delta:n.service-old}):null;if(feedbackMode(n)&&n.service!==old)n.lastServiceCause=cause;if(!completeMode(n))request("marc","technical-alert",4,cause);}
 if(feedbackMode(n)){
  // A local, illustrative monthly activity proxy, not GDP or a cash receipt.
  const activity=2+2*n.service;
  const report=causal(n,"market-observation",n.lastServiceCause?[n.lastServiceCause]:[],{activity,service:n.service});
  n.marketActivity=activity;n.publicReports.push({month:n.month,activity,service:n.service});
  emit("market","market","activity-"+activity);
  const oldPressure=n.pressure;
  n.pressure=Math.max(0,Math.min(6,n.pressure+(activity<=4?1:-1)));
  const pressureCause=causal(n,"pressure-update",[report,...(n.lastPressureCause?[n.lastPressureCause]:[])],{before:oldPressure,after:n.pressure});
  n.lastPressureCause=pressureCause;
  if(n.pressure>=3)n.pressureBand="strained";else if(n.pressure<=1)n.pressureBand="normal";
  // Different actors can initiate different responses; threshold gates eligibility, never action.
  if(personalityMode(n)){for(const id of ACTORS){if(activity<=4)observePerson(n,id,"service-strain",report,"public");else if(oldPressure>0)observePerson(n,id,"service-recovery",report,"public");}
   if(!completeMode(n)&&n.pressureBand==="strained"){const pick=selectPersonalInitiative(n,"noor",[{kind:"trade-pressure",base:12,trait:"assertiveness",coop:-1,stress:1,offset:1,urgency:4},{kind:"mutual-aid",base:12,trait:"empathy",coop:1,stress:-1,offset:2,urgency:3}],710);if(pick.kind)request("noor",pick.kind,pick.urgency,[report,pressureCause]);}
  }else if(n.pressureBand==="strained"&&rnd(n.seed,n.month,61)%3!==0)
    request("noor","trade-pressure",4,[report,pressureCause]);
  if(!completeMode(n)&&n.pressureBand==="strained"&&rnd(n.seed,n.month,62)%3===0)
    request("amina","service-hearing",3,[report,pressureCause]);
  if(!completeMode(n)&&n.budget<=1&&n.lastBudgetCause&&rnd(n.seed,n.month,63)%2===0)
    request("estelle","budget-pressure",4,n.lastBudgetCause);
  if(!completeMode(n)&&n.service===2&&oldPressure>=2&&n.pressure<oldPressure&&rnd(n.seed,n.month,64)%2===0)
    request("noor","recovery-dialogue",2,[report,pressureCause]);
  if(completeMode(n)){for(const id of ACTORS.filter(x=>x!=="player")){const candidates=roleOptions(n,id,oldPressure);const pick=rolePick(n,id,candidates);const p=n.profiles[id];const parents=[report,pressureCause,p.lastPersonalCause,p.valueLastCause,...p.history.filter(h=>h.month===n.month).map(h=>h.appraisal),...(n.lastBudgetCause?[n.lastBudgetCause]:[])].filter(Boolean);const decision=causal(n,"npc-deliberation",parents,{actor:id,eligible:candidates.map(c=>c.kind),chosen:pick.chosen.kind,scores:pick.scores,rule:COMPLETE_RULE});const key=id+":"+(pick.chosen.kind??"wait");n.agendaCounts[key]=(n.agendaCounts[key]||0)+1;if(pick.chosen.kind)request(id,pick.chosen.kind,pick.chosen.urgency,decision);}}
 }
 if(!completeMode(n)&&n.month===1)request("amina","independent-review",3);
 if(!completeMode(n)&&rnd(n.seed,n.month,21)%3===0){const heard=n.memories.filter(m=>m.actor==="noor"&&m.kind==="heard").length;const missed=n.memories.filter(m=>m.actor==="noor"&&m.kind==="unanswered").length;request("noor",heard>missed?"committee-invitation":"unresolved-complaint",heard>missed?2:4);}
 if(!completeMode(n)&&rnd(n.seed,n.month,31)%4===0)request("marc","technical-report",2);
 if(!completeMode(n)&&rnd(n.seed,n.month,41)%4===0)request("estelle","accounts-review",3);
 if(!completeMode(n)&&rnd(n.seed,n.month,51)%5===0)request("amina","mediation",2);
 // Director only selects an existing fact, with actor cooldown and finite request lifetime.
 const eligible=n.requests.filter(r=>n.month-(n.lastScene[r.actor]??-99)>=2);
 eligible.sort((a,b)=>(b.urgency*4+(n.month-b.created))-(a.urgency*4+(n.month-a.created))||((rnd(n.seed,n.month,100+a.actor.charCodeAt(0))%100)-(rnd(n.seed,n.month,100+b.actor.charCodeAt(0))%100))||(a.id<b.id?-1:a.id>b.id?1:0));
 if(eligible.length){const r=eligible[0];n.scene=r.id;n.lastScene[r.actor]=n.month;emit("scene",r.actor,r.kind);}
 else emit("quiet","world","no eligible scene");
 check(n);return n;
}
function act(s,action,stance="unchanged"){
 if(!options(s).includes(action)||s.month===0)throw Error("invalid action");
 if(!STANCES.includes(stance)||(!completeMode(s)&&stance!=="unchanged"))throw Error("invalid player stance");
 const n=JSON.parse(JSON.stringify(s));const r=n.requests.find(x=>x.id===n.scene);
 n.choices.push({month:n.month,scene:n.scene,action,...(completeMode(n)?{stance}:{})});
 if(r){
  if(action==="repair"){n.budget--;n.committed++;n.repairAuthority--;const cause=causal(n,"repair-authorized",[r.cause],{cost:1,authority:"fictional-preauthorization"});if(feedbackMode(n))n.lastBudgetCause=cause;const scheduled=causal(n,"repair-scheduled",[cause],{due:n.month+1});n.pendingRepairs.push({due:n.month+1,cause:scheduled});}
  const kind=action==="repair"?"maintenance-authorized":action==="respond"?"heard":action==="defer"?"unanswered":action==="delegate"?"delegated":"declined";
  n.memories.push({actor:r.actor,kind,at:n.month,ref:r.id});
  if(personalityMode(n)){const decision=causal(n,"person-experience",[r.cause],{actor:r.actor,action,request:r.id});observePerson(n,r.actor,kind,decision,"private:"+r.actor);observePerson(n,"player",kind,decision,"private:player");}
  n.events.push({month:n.month,type:"decision",actor:r.actor,detail:action+":"+r.kind});
  if(action!=="defer")n.requests=n.requests.filter(x=>x.id!==r.id);
 }
 if(completeMode(n)&&stance!=="unchanged"){const source=causal(n,"player-stated-priority",[],{actor:"player",stance,rule:COMPLETE_RULE});selectPlayerPriority(n,stance,source);}
 closePersonalMonth(n);
 n.scene=null;n.phase=n.month===12?"ENDED":"READY";if(n.month===12)n.ended=true;
 check(n);return n;
}
export {rnd,start,options,check,tick,act,observePerson,closePersonalMonth,makeProfiles,selectPersonalInitiative,causal,ARCHETYPES,configureProfile,makePlasticProfiles,OCEAN,makeOceanProfiles,oceanAppraisal,oceanUtility,roleOptions,rolePick,encodeSave,decodeSave,CONFIGS,STANCES};
