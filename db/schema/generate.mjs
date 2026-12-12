import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
function generate(m){
 const qi=s=>'"'+s.replaceAll('"','""')+'"',lit=s=>"'"+s.replaceAll("'","''")+"'",cols=a=>a.map(qi).join(", ");
 const open=new Map();for(const o of m.openItems){if(!open.has(o.relation))open.set(o.relation,[]);open.get(o.relation).push(o.field);}
 const rs=new Map(m.relations.map(r=>[r.name,r])),tables=[],indexes=[],triggers=[],mapping=[],guards=[],ownerChecks=[];
 const isProjection=f=>f.presence==="DERIVED_CANDIDATE"||["REFERENCE_PROJECTION","PROFILE_PROJECTION"].includes(f.type);
 const integer=new Set(["LOGICAL_INSTANT","SIGNED_INTEGER","NONNEG_INTEGER","COMMIT_WATERMARK","BOUNDED_SCORE"]);
 const decimal=new Set(["EXACT_NUMBER","MONEY_EXACT","VOTE_WEIGHT_EXACT"]);
 const json=new Set(["STRUCTURED_CONTRACT","TAGGED_VALUE_CONTRACT"]);
 const pending=new Set(["STRUCTURED_VALUE_PENDING","DISCRIMINATED_REFERENCE_PENDING","TYPED_REFERENCE_PENDING"]);
 const strings=new Set(["ID","DOMAIN_CODE","VERSION_TOKEN","CALENDAR_DATE","DIGEST","TEXT","REFERENCE_INSTANT","CURRENCY_CODE","UNIT_CODE","PERIOD_KEY","SEED"]);
 const phaseList=m.relations.find(r=>r.name==="world_session").fields.find(f=>f.name==="phase").domain.values;
 function decimalCheck(q,nonnegative){
  // Exact decimal lexeme, no exponents or binary floating point. Scale and arithmetic are not qualified.
  const a=nonnegative?q:`(CASE WHEN substr(${q},1,1)='-' THEN substr(${q},2) ELSE ${q} END)`;
  return `${a}<>'' AND ${a} NOT GLOB '*[^0-9.]*' AND substr(${a},1,1) GLOB '[0-9]' AND substr(${a},-1,1) GLOB '[0-9]' AND length(${a})-length(replace(${a},'.',''))<=1 AND (substr(${a},1,1)<>'0' OR length(${a})=1 OR substr(${a},2,1)='.')${nonnegative?"":` AND ${q}<>'-0'`}`;
 }
 for(const r of m.relations){
  const defs=[],checks=[],keys=[],ix=[],blocked=open.has(r.name),persisted=r.fields.filter(f=>!isProjection(f));
  const names=new Set(persisted.map(f=>f.name));
  const requireCols=a=>{if(a.some(c=>!names.has(c)))throw Error(r.name+" missing "+a.join(","));};
  function addCheck(expr,id){checks.push(`CHECK (${expr})`);guards.push({relation:r.name,id,layer:"SQL_CHECK",expression:expr});}
  for(const f of r.fields){
   if(isProjection(f)){mapping.push({relation:r.name,field:f.name,logicalType:f.type,physical:null,disposition:"PROJECTION_NOT_STORED"});continue;}
   const q=qi(f.name),d=f.domain??{},isInt=integer.has(f.type)||(f.type==="EXACT_NUMBER"&&d.scale===0);
   if(!isInt&&!decimal.has(f.type)&&!json.has(f.type)&&!pending.has(f.type)&&!strings.has(f.type))throw Error("unknown type "+f.type);
   const type=isInt?"INTEGER":"TEXT",required=["REQUIRED","REQUIRED_CANDIDATE"].includes(f.presence);
   defs.push(`${q} ${type}${required?" NOT NULL":""}`);
   mapping.push({relation:r.name,field:f.name,logicalType:f.type,physical:type,nullable:!required,disposition:blocked?"TABLE_WRITE_BLOCKED":pending.has(f.type)?"UNRESOLVED":"CANDIDATE",note:decimal.has(f.type)&&!isInt?"Decimal text transport; no SQL arithmetic before precision decision":undefined});
   if(pending.has(f.type)||open.get(r.name)?.includes(f.name))continue;
   if(d.values&&d.values.length&&d.values.every(v=>typeof v==="string"))addCheck(`${q} IN (${d.values.map(lit).join(", ")})`,"ENUM:"+f.name);
   if(["ID","VERSION_TOKEN","DOMAIN_CODE","CURRENCY_CODE","UNIT_CODE","PERIOD_KEY","SEED","DIGEST"].includes(f.type))addCheck(`length(${q})>0`,"NONEMPTY:"+f.name);
   if(["LOGICAL_INSTANT","NONNEG_INTEGER"].includes(f.type))addCheck(`${q}>=0`,"NONNEG:"+f.name);
   if(f.type==="COMMIT_WATERMARK")addCheck(`${q}>0`,"POSITIVE:"+f.name);
   if(f.type==="BOUNDED_SCORE")addCheck(`${q} BETWEEN ${d.min??0} AND ${d.max??100}`,"BOUNDS:"+f.name);
   else if(isInt&&(d.min!==undefined||d.max!==undefined)){if(d.min!==undefined)addCheck(`${q}>=${d.min}`,"MIN:"+f.name);if(d.max!==undefined)addCheck(`${q}<=${d.max}`,"MAX:"+f.name);}
   if(decimal.has(f.type)&&!isInt)addCheck(decimalCheck(q,["MONEY_EXACT","VOTE_WEIGHT_EXACT"].includes(f.type)),"DECIMAL_LEXEME:"+f.name);
   if(json.has(f.type))addCheck(`CASE WHEN json_valid(${q}) THEN json_type(${q}) IN ('object','array') ELSE 0 END${required?"":` OR ${q} IS NULL`}`,"JSON_SHAPE:"+f.name);
  }
  requireCols(r.pk);keys.push(`PRIMARY KEY (${cols(r.pk)})`);
  const uniqueSets=new Set();
  for(const u of r.unique){
   requireCols(u.columns);
   if(u.when==="always"){const key=u.columns.join("|");if(!uniqueSets.has(key)&&key!==r.pk.join("|")){keys.push(`UNIQUE (${cols(u.columns)})`);uniqueSets.add(key);}}
   else {
    let where;
    if(u.when==="reference present"){const nullable=u.columns.filter(c=>!["REQUIRED","REQUIRED_CANDIDATE"].includes(r.fields.find(f=>f.name===c).presence));if(!nullable.length)throw Error("empty partial");where=nullable.map(c=>qi(c)+" IS NOT NULL").join(" AND ");}
    else{const match=u.when.match(/^([a-z_]+) = ([A-Z_]+)$/);if(!match)throw Error("unhandled partial "+u.when);requireCols([match[1]]);where=qi(match[1])+" = "+lit(match[2]);}
    ix.push({columns:u.columns,where,unique:true,source:u.source});
   }
  }
  for(const k of r.foreignKeys){
   requireCols(k.columns);
   const target=rs.get(k.target);if(!target||k.targetColumns.some(c=>!target.fields.some(f=>f.name===c&&!isProjection(f))))throw Error("invalid target "+k.target);
   keys.push(`FOREIGN KEY (${cols(k.columns)}) REFERENCES ${qi(k.target)} (${cols(k.targetColumns)})${k.association==="D03-PARTY-CURRENT-STATUTE"?" DEFERRABLE INITIALLY DEFERRED":""}`);
   if(k.optional){
    const nullable=k.optionalGroupColumns??k.columns.filter(c=>r.fields.find(f=>f.name===c)?.presence==="OPTIONAL_GROUP");
    if(!nullable.length)throw Error("empty optional "+r.name);
    if(nullable.length>1)addCheck(`(${nullable.map(c=>qi(c)+" IS NULL").join(" AND ")}) OR (${nullable.map(c=>qi(c)+" IS NOT NULL").join(" AND ")})`,"OPTIONAL_GROUP:"+k.association);
   }
   if(k.unique&&!r.unique.some(u=>u.columns.join("|")===k.columns.join("|")||u.source===k.association))throw Error("FK unique omitted "+r.name);
  }
  for(const g of r.unionGroups??[]){
   const all=[...new Set(g.alternatives.flatMap(a=>a.columns.filter(c=>c!=="world_id")))];
   const choices=g.alternatives.map(a=>{const selected=a.columns.filter(c=>c!=="world_id");return `(${qi(g.discriminator)} IS ${lit(a.kind)} AND ${selected.map(c=>qi(c)+" IS NOT NULL").concat(all.filter(c=>!selected.includes(c)).map(c=>qi(c)+" IS NULL")).join(" AND ")})`;});
   if(g.optional)choices.push(`(${qi(g.discriminator)} IS NULL AND ${all.map(c=>qi(c)+" IS NULL").join(" AND ")})`);
   addCheck(choices.join(" OR "),"EXCLUSIVE_UNION:"+g.discriminator);
  }
  if(names.has("valid_interval_from")&&names.has("valid_interval_to"))addCheck(`"valid_interval_to" IS NULL OR "valid_interval_to">"valid_interval_from"`,"INTERVAL");
  if(r.name==="relationship")addCheck(`"observer_id"<>"subject_id"`,"NO_SELF_RELATION");
  if(r.name==="command_receipt")addCheck(`("status"='APPLIED' AND "reason" IS NULL) OR ("status"='REJECTED' AND "reason" IS NOT NULL AND length("reason")>0)`,"RECEIPT_REASON");
  if(r.name==="actor_observation")addCheck(`("claim_claim_id" IS NOT NULL) + ("fact_fact_id" IS NOT NULL) = 1`,"ONE_OBSERVED_SOURCE");
  if(r.name==="causal_link")addCheck(`"cause_ref"<>"effect_ref"`,"NO_SELF_CAUSE");
  if(r.name==="domain_fact")addCheck(`"occurred_at"<="recorded_at"`,"FACT_TIME");
  if(r.name==="election")addCheck(`"close_at">"open_at"`,"ELECTION_WINDOW");
  tables.push({name:r.name,sql:`CREATE TABLE ${qi(r.name)} (\n  ${[...defs,...keys,...checks].join(",\n  ")}\n) STRICT;`});
  if(blocked)for(const op of ["INSERT","UPDATE"])triggers.push({relation:r.name,id:"unqualified_"+r.name+"_"+op.toLowerCase(),sql:`CREATE TRIGGER ${qi("unqualified_"+r.name+"_"+op.toLowerCase())} BEFORE ${op} ON ${qi(r.name)} BEGIN SELECT RAISE(ABORT, 'D04_UNQUALIFIED:${r.name}'); END;`});
  if(["command_receipt","domain_fact"].includes(r.name))for(const op of ["UPDATE","DELETE"])triggers.push({relation:r.name,id:"immutable_"+r.name+"_"+op.toLowerCase(),sql:`CREATE TRIGGER ${qi("immutable_"+r.name+"_"+op.toLowerCase())} BEFORE ${op} ON ${qi(r.name)} BEGIN SELECT RAISE(ABORT, 'IMMUTABLE:${r.name}'); END;`});
  if(["command_receipt","domain_fact"].includes(r.name)){
   // REPLACE may bypass DELETE triggers when recursive_triggers=OFF. Reject all conflicting inserts.
   const conflict=r.name==="command_receipt"?'prior."world_id"=NEW."world_id" AND prior."command_id"=NEW."command_id"':'prior."world_id"=NEW."world_id" AND (prior."fact_id"=NEW."fact_id" OR prior."commit_sequence"=NEW."commit_sequence")';
   const id="immutable_"+r.name+"_insert";
   triggers.push({relation:r.name,id,sql:`CREATE TRIGGER ${qi(id)} BEFORE INSERT ON ${qi(r.name)} WHEN EXISTS (SELECT 1 FROM ${qi(r.name)} AS prior WHERE ${conflict}) BEGIN SELECT RAISE(ABORT, 'IMMUTABLE:${r.name}'); END;`});
  }
  const prefixes=[r.pk,...r.unique.filter(u=>u.when==="always").map(u=>u.columns)];
  for(const k of r.foreignKeys){if(!prefixes.some(p=>k.columns.every((c,i)=>p[i]===c))){ix.push({columns:k.columns,unique:false,source:"FK:"+k.association});prefixes.push(k.columns);}}
  const seen=new Set();for(const i of ix){const key=JSON.stringify([i.columns,i.where,i.unique]);if(seen.has(key))continue;seen.add(key);const id="ix_"+r.name+"_"+seen.size;indexes.push({relation:r.name,id,sql:`CREATE ${i.unique?"UNIQUE ":""}INDEX ${qi(id)} ON ${qi(r.name)} (${cols(i.columns)})${i.where?" WHERE "+i.where:""};`,source:i.source});}
  for(const check of r.checks)ownerChecks.push({relation:r.name,contract:check,status:"OWNER_REVIEW_REQUIRED",note:"May overlap SQL checks; full semantics not established"});
 }
 const base=tables.map(t=>t.sql).join("\n\n")+"\n\n"+triggers.map(t=>t.sql).join("\n")+"\n";
 const idx=indexes.map(i=>i.sql).join("\n")+"\n";
 return {base,idx,tables,indexes,triggers,mapping,guards,ownerChecks,blocked:[...open].map(([relation,fields])=>({relation,fields})),phaseList};
}
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'../..');
const model=JSON.parse(fs.readFileSync(path.join(root,'docs/data/mld-model.json'),'utf8'));
const x=generate(model);
for(const [p,data] of Object.entries({'db/schema/001_baseline.sql':x.base,'db/schema/002_indexes.sql':x.idx,'db/schema/physical-map.json':JSON.stringify({mapping:x.mapping,guards:x.guards,ownerChecks:x.ownerChecks,blocked:x.blocked},null,2)+'\n'})){const full=path.join(root,p);if(process.argv.includes('--check')){if(fs.readFileSync(full,'utf8')!==data)throw Error('drift: '+p);}else fs.writeFileSync(full,data);}
