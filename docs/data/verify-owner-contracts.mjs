import fs from 'node:fs';
import assert from 'node:assert/strict';
const read=n=>JSON.parse(fs.readFileSync(new URL(n,import.meta.url),'utf8'));
function qualifyOwners(m,guards,resolved){
 const rs=new Map(m.relations.map(r=>[r.name,r])),eq=(x,y)=>JSON.stringify(x)===JSON.stringify(y),out=[];const ck=(v,n)=>{if(!v)throw Error(n);out.push(n);};
 function findFK(r,id){const [a,target]=id.split(":");const ks=r.foreignKeys.filter(k=>k.association===a&&(!target||k.target===target));if(ks.length!==1)throw Error("ambiguous owner edge "+r.name+" "+id);return ks[0];}
 // Test actual paths with synthetic rows keyed by the model's declared columns.
 for(const g of guards){
  const chain=[rs.get(g.relation)];const edges=g.ownerPath.map(id=>{const k=findFK(chain[chain.length-1],id);chain.push(rs.get(k.target));return k;});ck(chain.at(-1).name==="world_country",g.relation+" reaches pin authority");
  const rows=chain.map((r,i)=>Object.fromEntries(r.fields.map(f=>[f.name,f.name==="world_id"?"world-A":f.name.includes("version")?"v1":"id-"+i+"-"+f.name])));
  const last=rows.at(-1);last.country_pack_manifest_002_pack_id="pack-A";last.country_pack_manifest_002_version="v1";
  for(let i=edges.length-1;i>=0;i--){const k=edges[i];k.columns.forEach((col,j)=>rows[i][col]=rows[i+1][k.targetColumns[j]]);}
  rows[0][g.packColumns[0]]="pack-A";rows[0][g.packColumns[1]]="v1";
  const valid=rr=>edges.every((k,i)=>eq(k.columns.map(c=>rr[i][c]),k.targetColumns.map(c=>rr[i+1][c])))&&eq(g.packColumns.map(c=>rr[0][c]),[rr.at(-1).country_pack_manifest_002_pack_id,rr.at(-1).country_pack_manifest_002_version]);
  ck(valid(rows),g.relation+" accepts exact owner pin");
  const wrong=JSON.parse(JSON.stringify(rows));wrong[0][g.packColumns[1]]="v2";ck(!valid(wrong),g.relation+" rejects foreign version");
  const foreign=JSON.parse(JSON.stringify(rows));foreign.at(-1).world_id="world-B";ck(!valid(foreign),g.relation+" rejects foreign world");
  const wrongPack=JSON.parse(JSON.stringify(rows));wrongPack[0][g.packColumns[0]]="pack-B";ck(!valid(wrongPack),g.relation+" rejects foreign pack");
 }
 for(const x of resolved){const f=rs.get(x.relation).fields.find(f=>f.name===x.field);ck(eq(f.domain,x.domain)&&f.presence===x.presence,x.relation+"."+x.field+" contract linked");if(x.domain.values){ck(new Set(x.domain.values).size===x.domain.values.length,x.relation+"."+x.field+" enum unique");ck(!x.domain.values.includes("__INVALID__"),x.relation+"."+x.field+" rejects unknown code");}}
 for(const [name,id] of [["memory","MA-029"],["relationship_modifier","MA-026"]]){const k=rs.get(name).foreignKeys.find(k=>k.association===id);ck(k.targetColumns.includes("character_030_character_id"),name+" observation actor consistency");}
 return {passed:out.length,results:out,scope:"Synthetic owner-path and contract tests, not DB enforcement or final owner ratification"};
}
const c=read('mld-owner-contracts.json');const report=qualifyOwners(read('mld-model.json'),c.guards,c.resolved);assert.deepEqual(report,read('mld-owner-checks.json'));console.log(report.passed+' owner-contract fixture checks passed');
