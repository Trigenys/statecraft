// Experimental provider-neutral contract; not a production schema.
export const SCHEMA = {
  "version": 1,
  "morphology": [
    "height",
    "build",
    "faceWidth",
    "jawWidth",
    "noseWidth",
    "eyeSpacing"
  ],
  "slots": {
    "skin": "skin",
    "hair": "hair",
    "outfit": "outfit",
    "accessory": "accessory"
  },
  "required": [
    "skin",
    "hair",
    "outfit"
  ],
  "optional": [
    "accessory"
  ]
};
export function validateAppearance(value,catalog){
 const errors=[];
 if(!value||typeof value!=="object"||Array.isArray(value))return ["appearance:object"];
 if(value.version!==SCHEMA.version)errors.push("version");
 if(typeof value.characterId!=="string"||!value.characterId.trim())errors.push("characterId");
 const allowedKeys=new Set(["version","characterId","morphology","assets","hairColor"]);
 for(const key of Object.keys(value))if(!allowedKeys.has(key))errors.push("unknown:"+key);
 const m=value.morphology;
 if(!m||typeof m!=="object"||Array.isArray(m))errors.push("morphology:object");
 else {
  for(const key of SCHEMA.morphology)if(typeof m[key]!=="number"||!Number.isFinite(m[key])||m[key]<-1||m[key]>1)errors.push("morphology:"+key);
  for(const key of Object.keys(m))if(!SCHEMA.morphology.includes(key))errors.push("morphology:unknown:"+key);
 }
 if(typeof value.hairColor!=="string"||!/^#[0-9a-f]{6}$/i.test(value.hairColor))errors.push("hairColor");
 const a=value.assets;
 if(!a||typeof a!=="object"||Array.isArray(a))errors.push("assets:object");
 else {
  for(const slot of SCHEMA.required)if(typeof a[slot]!=="string"||!a[slot])errors.push("assets:required:"+slot);
  for(const [slot,id] of Object.entries(a)){
   if(!Object.hasOwn(SCHEMA.slots,slot)){errors.push("assets:unknown:"+slot);continue;}
   if(id===null&&SCHEMA.optional.includes(slot))continue;
   if(typeof id!=="string"||!Object.hasOwn(catalog,id)){errors.push("assets:missing:"+slot);continue;}
   const item=catalog[id];
   if(!item||item.slot!==slot||item.approved!==true||typeof item.provenance!=="string"||!item.provenance.trim()||typeof item.license!=="string"||!item.license.trim())errors.push("assets:unqualified:"+slot);
  }
 }
 return errors;
}
export function canonicalAppearance(value,catalog){
 const errors=validateAppearance(value,catalog);
 if(errors.length)throw new Error(errors.join(","));
 return {version:SCHEMA.version,characterId:value.characterId,morphology:Object.fromEntries(SCHEMA.morphology.map(k=>[k,value.morphology[k]===0?0:value.morphology[k]])),assets:Object.fromEntries(Object.keys(SCHEMA.slots).map(k=>[k,value.assets[k]??null])),hairColor:value.hairColor.toLowerCase()};
}
