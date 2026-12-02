'use strict';
const VoiceRouting={
 catalog:{},available:[],canonical:{},
 setCatalog(voices){for(const v of voices){const gender=String(v.gender||'unknown').toLowerCase();this.catalog[v.id]=['male','female'].includes(gender)?gender:'unknown';this.canonical[v.id]=v.id;if(v.label){this.catalog[v.label]=this.catalog[v.id];this.canonical[v.label]=v.id}for(const name of v.aliases||[]){this.catalog[name]=this.catalog[v.id];this.canonical[name]=v.id}}this.available=[...new Set(voices.map(v=>v.id))]},
 normalize(name){return this.canonical[name]||name},
 defaults(){return{enabled:true,male:['Hải Đăng'],female:['Mai Anh'],unknownVoice:'',autoCreate:false}},
 compatible(p,config){if(p.mode!=='preset'||!['male','female'].includes(p.gender)||!p.voice)return true;const known=this.catalog[this.normalize(p.voice)];if(known&&known!=='unknown')return known===p.gender;const own=(config[p.gender]||[]).map(v=>this.normalize(v)),other=(config[p.gender==='male'?'female':'male']||[]).map(v=>this.normalize(v));return !other.includes(this.normalize(p.voice))||own.includes(this.normalize(p.voice))},
 signature(p){return p.mode==='source'?(p.sample?'sample:'+p.sample:''):p.mode==='upload'?(p.reference?'sample:'+p.reference:''):(p.voice?'preset:'+this.normalize(p.voice):'')},
 assign(people,config,{force=false,cloneMissing=false,fillMissing=false}={}){
  if(!config.enabled&&!fillMissing)return people.map(p=>({...p}));
  const result=people.map(p=>({...p,mode:p.mode||'preset',...(p.voice?{voice:this.normalize(p.voice)}:{})})),used=new Set();
  for(const p of result){
   // An empty manual selection is still missing. Repair a missing source only on explicit fill.
   if(fillMissing&&p.mode==='source'&&!p.sample){p.mode='preset';p.voiceManual=false}
   if(p.mode!=='preset'||p.voiceManual&&!force&&p.voice&&this.compatible(p,config)){const key=this.signature(p);if(key)used.add(key)}
  }
  for(const p of result){
   if(p.mode!=='preset'||p.voiceManual&&!force&&p.voice&&this.compatible(p,config))continue;
   if(!force&&p.voice&&this.compatible(p,config)){used.add('preset:'+p.voice);continue}
   const known=['male','female'].includes(p.gender);
   // Preserve an unknown source voice instead of inventing a male/female category.
   if(!known&&cloneMissing&&p.sample){p.mode='source';p.voice='';used.add('sample:'+p.sample);continue}
   const candidates=known?[...(config[p.gender]||[]),...this.available.filter(v=>this.catalog[v]===p.gender)]:[config.unknownVoice||''];
   const pool=[...new Set(candidates.map(v=>this.normalize(v)).filter(v=>v&&this.compatible({...p,voice:v},config)))];
   const voice=pool.find(v=>!used.has('preset:'+v))||pool[0];
   if(voice){p.voice=voice;p.voiceManual=false;used.add('preset:'+voice)}
   else if(cloneMissing&&p.sample){p.mode='source';p.voice='';used.add('sample:'+p.sample)}
   else if(p.voice!==undefined||pool.length){p.voice='';p.voiceManual=false}
  }
  return result
 },
 issues(people,captions,config=this.defaults()){const used=new Set(),active=new Set(captions.map(c=>c.speaker)),missing=[],duplicates=[],genderMismatch=[];for(const p of people.filter(p=>active.has(p.id))){const key=this.signature(p);if(!key)missing.push(p.name||p.id);else if(used.has(key))duplicates.push(p.name||p.id);else used.add(key);if(!this.compatible(p,config))genderMismatch.push(p.name||p.id)}const unassigned=captions.filter(c=>!c.speaker||!people.some(p=>p.id===c.speaker)).length;return{missing,duplicates,unassigned,genderMismatch}},
 ready(people,captions,config){const i=this.issues(people,captions,config);return captions.length>0&&!i.missing.length&&!i.unassigned&&!i.genderMismatch.length},
};
if(typeof module!=='undefined')module.exports=VoiceRouting;
