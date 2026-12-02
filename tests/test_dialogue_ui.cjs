const fs=require('fs'),vm=require('vm'),assert=require('assert');
const source=fs.readFileSync('dist/dialogue.js','utf8');
const nodes=[{disabled:false},{disabled:true}],errors=[];
const c={state:{captions:[{text:'A',speaker:'A'}],editor:{clips:[]}},video:{src:'source-a'},$:()=>({hidden:true}),JSON,Error,document:{querySelector:()=>({querySelectorAll:()=>nodes})},error:e=>errors.push(e.message),refresh(){}};
vm.createContext(c);vm.runInContext(source.slice(source.indexOf('let busy=false;'),source.indexOf('function model()'))+'\nthis.guard=guard;this.task=task;',c);
(async()=>{
 let unchanged=c.guard();unchanged();c.state.captions[0].speaker='B';assert.throws(unchanged,/timeline đã đổi/);
 unchanged=c.guard();c.video.src='source-b';assert.throws(unchanged,/timeline đã đổi/);
 unchanged=c.guard();c.state=structuredClone(c.state);assert.throws(unchanged,/timeline đã đổi/);
 let release;const first=c.task(()=>new Promise(resolve=>release=resolve));assert(nodes.every(n=>n.disabled));let duplicates=0;await c.task(()=>duplicates++);assert.equal(duplicates,0);release();await first;assert.deepEqual(nodes.map(n=>n.disabled),[false,true]);
 await c.task(()=>{throw Error('model failure')});assert.deepEqual(errors,['model failure']);assert.deepEqual(nodes.map(n=>n.disabled),[false,true]);
 console.log('Dialogue guards reject stale project results; task locking and error recovery passed');
})().catch(e=>{console.error(e);process.exit(1)});
