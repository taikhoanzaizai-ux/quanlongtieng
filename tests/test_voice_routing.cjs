const assert=require('assert'),V=require('../dist/voice-routing.js');
const cfg={enabled:true,male:['M1','M2'],female:['F1','F2']};
const people=[{id:'a',gender:'male',mode:'preset'},{id:'b',gender:'female',mode:'preset'},{id:'c',gender:'male',mode:'preset'},{id:'d',gender:'female',mode:'preset'},{id:'e',gender:'unknown',mode:'preset',voice:''}];
const assigned=V.assign(people,cfg);assert.deepEqual(assigned.map(p=>p.voice),['M1','F1','M2','F2','']);assert.equal(people[0].voice,undefined);
assert(!V.ready(assigned,[{speaker:'e'}]));assert(V.ready(assigned,[{speaker:'a'},{speaker:'c'},{speaker:'a'}]));
const manual=[{id:'a',gender:'male',mode:'preset',voice:'custom',voiceManual:true},{id:'b',gender:'female',mode:'upload',reference:'file.wav'}];
assert.equal(V.assign(manual,cfg)[0].voice,'custom');assert.equal(V.assign(manual,cfg,{force:true})[0].voice,'M1');assert.deepEqual(V.assign(manual,cfg,{force:true})[1],manual[1]);
assert.deepEqual(V.assign(people,{...cfg,enabled:false}),people);assert.equal(V.assign(people,{...cfg,male:[]})[0].voice,undefined);
console.log('Male/female voice pools, per-person stable assignment, manual/clone preservation and unknown handling passed');

const shortage=V.assign([{id:'a',gender:'male',mode:'preset'},{id:'b',gender:'male',mode:'preset'}],{enabled:true,male:['M1'],female:[]});assert.equal(shortage[0].voice,'M1');assert.equal(shortage[1].voice,'M1');assert(V.ready(shortage,[{speaker:'a'},{speaker:'b'}]));
const reserved=V.assign([{id:'a',mode:'preset',voice:'M1',voiceManual:true,gender:'male'},{id:'b',mode:'preset',gender:'male'}],{enabled:true,male:['M1','M2']});assert.equal(reserved[1].voice,'M2');
const clone=V.assign([{id:'a',mode:'preset',gender:'unknown',sample:'source.wav'}],V.defaults(),{cloneMissing:true});assert.equal(clone[0].mode,'source');assert(V.ready(clone,[{speaker:'a'}]));
assert(V.ready([{id:'a',mode:'preset',voice:'M1'},{id:'b',mode:'preset',voice:'M1'}],[{speaker:'a'},{speaker:'b'}]));
const reused=V.assign([{id:'a',gender:'male',mode:'preset',voice:'M1'},{id:'b',gender:'male',mode:'preset',voice:'M1'}],cfg);assert.deepEqual(reused.map(p=>p.voice),['M1','M1']);assert.deepEqual(reused.map(p=>p.id),['a','b']);

V.setCatalog([{id:'M1',label:'Male One',gender:'male'},{id:'M2',gender:'male'},{id:'F1',gender:'female'},{id:'F2',gender:'female'}]);
const capped=V.assign([{id:'a',gender:'male',mode:'preset'},{id:'b',gender:'male',mode:'preset'},{id:'c',gender:'female',mode:'preset'},{id:'d',gender:'female',mode:'preset'}],{enabled:true,male:['M1'],female:['F1']});assert.deepEqual(capped.map(p=>p.voice),['M1','M2','F1','F2']);
const wrong=V.assign([{id:'a',gender:'male',mode:'preset',voice:'F1',voiceManual:true}],{enabled:true,male:['M1'],female:['F1']});assert.equal(wrong[0].voice,'M1');
assert(!V.ready([{id:'a',gender:'male',mode:'preset',voice:'F1'}],[{speaker:'a'}]));assert.equal(V.assign([{id:'a',gender:'male',mode:'preset',voice:'Male One'}],V.defaults())[0].voice,'M1');
console.log('Automatic expansion uses unique category-correct presets; stale opposite-category voices are corrected');
// A blank manual choice and an unavailable source must be repairable on explicit fill.
const repairCfg={enabled:false,male:['M1'],female:['F1'],unknownVoice:'F1'};
const damaged=[{id:'1',mode:'preset',gender:'male',voice:'',voiceManual:true},{id:'2',mode:'source',gender:'female',sample:null,voice:''},{id:'3',gender:'male',voice:''},{id:'4',mode:'preset',gender:'unknown',voice:''},{id:'5',mode:'preset',gender:'unknown',sample:'clear-source.wav'},{id:'6',mode:'upload',reference:'chosen.wav',gender:'unknown'}];
assert.deepEqual(V.assign(damaged,repairCfg),damaged);const repaired=V.assign(damaged,repairCfg,{cloneMissing:true,fillMissing:true});
assert.deepEqual(repaired.map(p=>p.id),damaged.map(p=>p.id));assert.equal(repaired[0].voice,'M1');assert.equal(repaired[1].mode,'preset');assert.equal(repaired[1].voice,'F1');assert.equal(repaired[2].voice,'M2');assert.equal(repaired[3].voice,'F1');assert.equal(repaired[3].gender,'unknown');assert.equal(repaired[4].mode,'source');assert.equal(repaired[4].sample,'clear-source.wav');assert.equal(repaired[5].reference,'chosen.wav');assert(V.ready(repaired,repaired.map(p=>({speaker:p.id})),repairCfg));
const noGuess=V.assign([{id:'u',mode:'preset',gender:'unknown',voice:''}],{...repairCfg,unknownVoice:''},{fillMissing:true,cloneMissing:true});assert(!V.ready(noGuess,[{speaker:'u'}],repairCfg));
const blankUpload=V.assign([{id:'u',mode:'upload',reference:null}],repairCfg,{fillMissing:true});assert.equal(blankUpload[0].mode,'upload');assert(!V.ready(blankUpload,[{speaker:'u'}],repairCfg));
console.log('Explicit fill repairs six missing-voice cases even with auto-routing off, uses selected unknown fallback without inventing gender, preserves uploads and source samples');
