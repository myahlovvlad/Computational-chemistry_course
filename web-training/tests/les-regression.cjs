// Regression controls for spectra scales and untrusted dossier review status.
'use strict';
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const vm=require('node:vm');
function harness(filename,initial={}){
  const elements=new Map(),storage=new Map();
  const get=id=>{if(!elements.has(id))elements.set(id,{value:initial[id]??'',textContent:'',innerHTML:'',addEventListener(){},replaceChildren(){},append(){}});return elements.get(id)};
  const ctx=vm.createContext({window:{},document:{getElementById:get,createElement:()=>({})},localStorage:{getItem:k=>storage.get(k)??null,setItem:(k,v)=>storage.set(k,v)},structuredClone});
  vm.runInContext(fs.readFileSync(path.join(__dirname,'..',filename),'utf8'),ctx);
  return {api:ctx.window,get};
}
const s=harness('trainers/spectra/app.js',{energy:'4',sigma:'.12',concentration:'100',length:'1',stray:'.001',scale:'fixed'});
const a=s.api.spectralModel;
const p={energy:4,sigma:.06,concentration:100,length:1,stray:.001};
const narrow=a.gaussianProfile(p),wide=a.gaussianProfile({...p,sigma:.24});
assert.equal(narrow.ymax,wide.ymax);assert.ok(narrow.peak>wide.peak*3.99);
assert.ok(Math.abs(narrow.area-1)<1e-6&&Math.abs(wide.area-1)<1e-6);
assert.equal(a.gaussianProfile(p,true).ymax,1);
assert.ok(Math.abs(a.model(p).ideal_A-1)<1e-12);assert.ok(a.model(p).observed_A<a.model(p).ideal_A);
assert.match(s.get('plot').innerHTML,/фиксированная шкала/);
const d=harness('trainers/dossier/app.js').api.dossierTools;
const v={id:'v1',created_utc:'2026-11-28T00:00:00Z',kind:'calculated',question:'q',form:'B',source:'s',decision:'d',concept_map:{nodes:[],edges:[]},scientific_review:'PASS'};
const loaded=d.load({schema_version:1,versions:[v]});
assert.equal(loaded.versions[0].scientific_review,'NOT_RUN');
assert.equal(loaded.versions[0].declared_scientific_review,'PASS');
assert.equal(loaded.versions[0].review_provenance,'UNVERIFIED_IMPORT');
assert.equal(JSON.stringify(d.load(loaded)),JSON.stringify(loaded));
assert.throws(()=>d.load({schema_version:1,versions:[{...v,scientific_review:'VERIFIED_BY_MAGIC'}]}));
assert.throws(()=>d.load({schema_version:1,versions:[v,v]}));
console.log('LES browser-model regression: PASS (VM stubs; not browser/pilot)');
