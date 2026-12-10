import fs from "node:fs";
import assert from "node:assert/strict";
function ledger(s,a){
 const n=JSON.parse(JSON.stringify(s)),previous=n.receipts[a.id];const payload=JSON.stringify(a);
 if(previous){if(previous.payload!==payload)return {state:s,result:"CONFLICT"};return {state:s,result:previous.result};}
 let result="REJECTED";const c=n.commitments[a.commitment];
 if(Number.isSafeInteger(a.amount)&&a.amount>0&&a.authorized===true){
 if(a.kind==="reserve"&&!c&&a.amount<=n.limit-n.paid-Object.values(n.commitments).reduce((x,y)=>x+y.remaining,0)){n.commitments[a.commitment]={remaining:a.amount,paid:0,closed:false};result="OK";}
 if(a.kind==="pay"&&c&&!c.closed&&a.obligation&&!n.obligations[a.obligation]&&a.amount<=c.remaining&&a.amount<=n.cash){c.remaining-=a.amount;c.paid+=a.amount;n.paid+=a.amount;n.cash-=a.amount;n.vendor+=a.amount;n.obligations[a.obligation]=a.amount;n.journal.push({id:a.id,debit:a.amount,credit:a.amount});result="OK";}
 if(a.kind==="cancel"&&c&&!c.closed&&a.amount===c.remaining){c.remaining=0;c.closed=true;result="OK";}
 }
 n.receipts[a.id]={payload,result};
 if(n.cash+n.vendor!==100||n.paid+Object.values(n.commitments).reduce((x,y)=>x+y.remaining,0)>n.limit||n.cash<0||n.journal.some(j=>j.debit!==j.credit))throw Error("ledger invariant");
 return {state:n,result};
}
function agenda(s,a){const n=JSON.parse(JSON.stringify(s));if(a.kind==="accept"){
 if(!Number.isSafeInteger(a.from)||!Number.isSafeInteger(a.to)||a.from>=a.to||a.now>=a.expires||!a.available||n.some(r=>r.task===a.task||r.actor===a.actor&&Math.max(a.from,r.from)<Math.min(a.to,r.to)))return {state:s,result:"REJECTED"};
 n.push({task:a.task,actor:a.actor,from:a.from,to:a.to});return {state:n,result:"OK"};
 }if(a.kind==="cancel")return {state:n.filter(r=>r.task!==a.task),result:"OK"};return {state:s,result:"REJECTED"};}
function publish(s,c,interrupted){if(interrupted||!c.complete||!c.integrity||!c.compatible||!c.boundary||c.world!==s.world||c.watermark<s.watermark)return s;return {...c};}
function nextPhase(t,p,target){return target>p?[t,target]:[t+1,target];}
function ordered(q){return [...q].sort((a,b)=>a.tick-b.tick||a.phase-b.phase||a.priority-b.priority||a.seq-b.seq||(a.id<b.id?-1:a.id>b.id?1:0));}
function qualify(){
 const results=[];const test=(id,v)=>{if(!v)throw Error(id);results.push({id,status:"PASS"})};
 const s={limit:70,cash:100,vendor:0,paid:0,commitments:{},obligations:{},journal:[],receipts:{}};
 const r={id:"r1",kind:"reserve",commitment:"c1",amount:50,authorized:true};
 const x=ledger(s,r);test("FIN-01",x.result==="OK"&&x.state.cash===100&&x.state.commitments.c1.remaining===50);
 test("FIN-02",ledger(x.state,{...r,id:"r2",commitment:"c2",amount:21}).result==="REJECTED");
 test("FIN-03",ledger(x.state,r).state===x.state);test("FIN-04",ledger(x.state,{...r,amount:49}).result==="CONFLICT");
 const p={id:"p1",kind:"pay",commitment:"c1",obligation:"o1",amount:30,authorized:true};const y=ledger(x.state,p);
 test("FIN-05",y.result==="OK"&&y.state.paid===30&&y.state.cash===70&&y.state.commitments.c1.remaining===20);
 test("FIN-06",ledger(y.state,{...p,id:"p2"}).result==="REJECTED");test("FIN-07",ledger(y.state,{...p,id:"p3",obligation:"o3",amount:21}).result==="REJECTED");
 test("FIN-08",ledger(y.state,{...p,id:"p4",obligation:"o4",authorized:false}).result==="REJECTED");
 test("FIN-09",ledger(y.state,p).state===y.state);
 const z=ledger(y.state,{id:"c",kind:"cancel",commitment:"c1",amount:20,authorized:true});test("FIN-10",z.result==="OK"&&z.state.paid===30&&z.state.commitments.c1.remaining===0&&z.state.journal.length===1);
 test("FIN-11",ledger(z.state,{...p,id:"p5",obligation:"o5",amount:1}).result==="REJECTED");
 test("FIN-12",ledger(s,{...r,amount:1.5}).result==="REJECTED");
 const a={kind:"accept",task:"t1",actor:"a",from:5,to:8,now:1,expires:4,available:true},b=agenda([],a);test("AG-01",b.result==="OK");
 test("AG-02",agenda(b.state,{...a,task:"t2",from:7,to:9}).result==="REJECTED");
 test("AG-03",agenda(b.state,{...a,task:"t2",from:8,to:10}).result==="OK");
 test("AG-04",agenda(b.state,{...a,actor:"b"}).result==="REJECTED");
 test("AG-05",agenda([], {...a,now:4}).result==="REJECTED");
 test("AG-06",agenda([], {...a,available:false}).result==="REJECTED");
 test("AG-07",agenda([], {...a,to:5}).result==="REJECTED");
 test("AG-08",agenda(agenda(b.state,{kind:"cancel",task:"t1"}).state,a).result==="OK");
 const old={world:"w",watermark:10,version:1};const c={world:"w",watermark:11,version:2,complete:true,integrity:true,compatible:true,boundary:true};
 test("SAVE-01",publish(old,c,false).watermark===11);
 test("SAVE-02",publish(old,c,true)===old);
 for(const [id,delta] of [["SAVE-03",{complete:false}],["SAVE-04",{integrity:false}],["SAVE-05",{compatible:false}],["SAVE-06",{boundary:false}],["SAVE-07",{world:"other"}],["SAVE-08",{watermark:9}]])test(id,publish(old,{...c,...delta},false)===old);
 test("TIME-01",JSON.stringify(nextPhase(5,2,4))==="[5,4]");test("TIME-02",JSON.stringify(nextPhase(5,4,2))==="[6,2]");test("TIME-03",JSON.stringify(nextPhase(5,2,2))==="[6,2]");
 const q=[{tick:1,phase:2,priority:1,seq:1,id:"b"},{tick:1,phase:1,priority:1,seq:1,id:"a"},{tick:1,phase:2,priority:1,seq:1,id:"a"}];test("TIME-04",ordered(q).map(x=>x.id).join("")==="aab");test("TIME-05",JSON.stringify(ordered(q))===JSON.stringify(ordered([...q].reverse())));
 return {status:"PASS",fixtureAssertions:results.length,results,scope:"Sequential pure-function fixtures only; no DB, actual race, crash, cryptography, country law, compensation implementation or native runtime qualification."};
}
const report=qualify();assert.deepEqual(report,JSON.parse(fs.readFileSync(new URL("./consistency-checks.json",import.meta.url),"utf8")));console.log(JSON.stringify(report,null,2));
