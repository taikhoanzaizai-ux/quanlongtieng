const assert=require('assert'),m=require('../dist/editor-math.js');
const clip=(id,start,duration,track=0,kind='video')=>({id,start,duration,track,kind,source_in:2,volume:.7,assetId:id,rotation:90,crop_left:10});
const a=[clip('a',0,2),clip('b',2,5),clip('fixed',7,4),clip('c',11,3),clip('d',14,1),clip('music',0,30,60,'audio')],before=JSON.stringify(a);
let r=m.shuffleSelected(a,['a','b','c','d'],()=>.999);assert(r.movedCount>=2);assert.deepEqual(r.clips.find(c=>c.id==='fixed'),a[2]);assert.deepEqual(r.clips.find(c=>c.id==='music'),a[5]);for(const c of r.clips){const original=a.find(x=>x.id===c.id);assert.deepEqual({...c,start:original.start},original)}assert.equal(JSON.stringify(a),before);
const gap=[clip('a',0,2),clip('b',4,3),clip('fixed',7,5)];r=m.shuffleSelected(gap,['a','b'],()=>0);assert.equal(r.clips.find(c=>c.id==='b').start,0);assert.equal(r.clips.find(c=>c.id==='a').start,5);assert.equal(r.clips.find(c=>c.id==='fixed').start,7);
const isolated=[clip('a',0,2),clip('fixed',2,4),clip('b',6,2)];r=m.shuffleSelected(isolated,['a','b'],()=>0);assert.equal(r.movedCount,2);assert.equal(r.clips[0].start,6);assert.equal(r.clips[2].start,0);assert.strictEqual(r.clips[1],isolated[1]);
const impossible=[clip('a',0,2),clip('fixed',2,4),clip('b',6,5)];r=m.shuffleSelected(impossible,['a','b'],()=>0);assert.equal(r.movedCount,0);assert.deepEqual(r.clips,impossible);
assert.equal(m.shuffleSelected(a,['a']).movedCount,0);assert.equal(m.shuffleSelected(a,[]).movedCount,0);assert.throws(()=>m.shuffleSelected([clip('a',0,3),clip('b',2,3)],['a','b']),/chồng/);
let seed=12;const rand=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296};
for(let trial=0;trial<500;trial++){
 const clips=[],ids=[];for(const track of [0,1]){let t=0;for(let i=0;i<12;i++){const c=clip(track+'-'+i,t,1+Math.floor(rand()*5),track);clips.push(c);if(rand()>.35)ids.push(c.id);t+=c.duration+Math.floor(rand()*2)}}
 const old=JSON.stringify(clips),result=m.shuffleSelected(clips,ids,rand);assert.equal(JSON.stringify(clips),old);assert.equal(new Set(result.clips.map(c=>c.id)).size,clips.length);
 for(const c of result.clips){const orig=clips.find(x=>x.id===c.id);if(!ids.includes(c.id))assert.deepEqual(c,orig);assert.deepEqual({...c,start:orig.start},orig)}for(const track of [0,1]){const group=m.sortedTrack(result.clips,track);for(let i=1;i<group.length;i++)assert(group[i].start>=group[i-1].start+group[i-1].duration-1e-8)}
}
console.log('Selected-only shuffle preserves fixed clips, source cuts, durations, gaps and tracks in 500 randomized projects');
