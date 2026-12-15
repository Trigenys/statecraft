import { SCHEMA, validateAppearance, canonicalAppearance } from "./appearance.mjs";
const fixture = {
  "skin0": {
    "slot": "skin",
    "approved": true,
    "provenance": "synthetic test fixture",
    "license": "test-only"
  },
  "hair0": {
    "slot": "hair",
    "approved": true,
    "provenance": "synthetic test fixture",
    "license": "test-only"
  },
  "outfit0": {
    "slot": "outfit",
    "approved": true,
    "provenance": "synthetic test fixture",
    "license": "test-only"
  },
  "unreviewed": {
    "slot": "hair",
    "approved": false,
    "provenance": "synthetic test fixture",
    "license": "test-only"
  }
};
const sample = {
  "version": 1,
  "characterId": "npc-001",
  "morphology": {
    "height": 0,
    "build": 0,
    "faceWidth": 0,
    "jawWidth": 0,
    "noseWidth": 0,
    "eyeSpacing": 0
  },
  "assets": {
    "skin": "skin0",
    "hair": "hair0",
    "outfit": "outfit0"
  },
  "hairColor": "#332211"
};
function runTests(SCHEMA,validateAppearance,canonicalAppearance,fixture,sample){
 let n=0; const ok=(x,label)=>{if(!x)throw Error(label);n++};
 const edit=(path,val)=>{const v=JSON.parse(JSON.stringify(sample));if(path.length===1)v[path[0]]=val;else v[path[0]][path[1]]=val;return v};
 ok(validateAppearance(sample,fixture).length===0,"valid sample");
 for(const k of SCHEMA.morphology){ok(validateAppearance(edit(["morphology",k],1.01),fixture).length>0,k+" bounds");ok(validateAppearance(edit(["morphology",k],-1),fixture).length===0,k+" lower edge")}
 ok(validateAppearance(edit(["morphology","height"],NaN),fixture).length>0,"NaN");
 ok(validateAppearance(edit(["morphology","height"],"0"),fixture).length>0,"string");
 ok(validateAppearance(edit(["assets","hair"],"skin0"),fixture).length>0,"wrong slot");
 ok(validateAppearance(edit(["assets","hair"],"unreviewed"),fixture).length>0,"unreviewed asset");
 ok(validateAppearance(edit(["assets","hair"],"unknown"),fixture).length>0,"unknown asset");
 ok(validateAppearance(edit(["assets","hair"],null),fixture).length>0,"required null");
 ok(validateAppearance(edit(["hairColor"],"#oops"),fixture).length>0,"invalid color");
 ok(validateAppearance(edit(["version"],2),fixture).length>0,"unknown version");
 ok(validateAppearance(edit(["personality"],{}),fixture).length>0,"personality is separate");
 ok(validateAppearance(edit(["assets","accessory"],null),fixture).length===0,"optional accessory");
 ok(validateAppearance(edit(["characterId"],""),fixture).length>0,"empty id");
 ok(validateAppearance(edit(["assets","hair"],"toString"),fixture).length>0,"prototype inherited id");
 const c=canonicalAppearance(sample,fixture);ok(JSON.stringify(c)===JSON.stringify(canonicalAppearance(JSON.parse(JSON.stringify(c)),fixture)),"roundtrip");
 ok(c.assets.accessory===null,"canonical optional");
 ok(canonicalAppearance(edit(["hairColor"],"#AABBCC"),fixture).hairColor==="#aabbcc","canonical color");
 let threw=false;try{canonicalAppearance(edit(["version"],99),fixture)}catch{threw=true}ok(threw,"reject invalid canonicalization");
 const reordered={...sample,morphology:Object.fromEntries(Object.entries(sample.morphology).reverse()),assets:Object.fromEntries(Object.entries(sample.assets).reverse())};
 ok(JSON.stringify(c)===JSON.stringify(canonicalAppearance(reordered,fixture)),"key ordering stable");
 return n;
}
console.log(runTests(SCHEMA,validateAppearance,canonicalAppearance,fixture,sample)+" assertions passed");
