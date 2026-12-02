const assert=require('assert'),m=require('../dist/editor-math.js');
const clip=(id,start,duration,track=0)=>({id,kind:track>=50?'audio':'video',start,duration,track,source_in:2,assetId:'file',volume:.7,rotation:90});
const a=[clip('a',0,3),clip('b',3,5),clip('c',8,2),clip('music',.5,20,60)];
const order=x=>m.sortedTrack(x,0).map(c=>c.id),starts=x=>m.sortedTrack(x,0).map(c=>c.start);
let x=m.place(a,{...a[0],start:9});assert.deepEqual(order(x),['b','c','a']);assert.deepEqual(starts(x),[0,5,7]);assert.deepEqual(x.find(c=>c.id==='music'),a[3]);assert.equal(x.find(c=>c.id==='a').source_in,2);
x=m.place(a,{...a[2],start:0});assert.deepEqual(order(x),['c','a','b']);assert.deepEqual(starts(x),[0,2,5]);
x=m.resize(a,{...a[1],duration:2});assert.deepEqual(starts(x),[0,3,5]);
x=m.resize(a,{...a[1],start:4,source_in:3,duration:4});assert.equal(x.find(c=>c.id==='b').start,3);assert.equal(x.find(c=>c.id==='b').source_in,3);assert.equal(x.find(c=>c.id==='c').start,7);
x=m.resize(a,{...a[0],duration:6});assert.deepEqual(starts(x),[0,6,11]);
x=m.place(a,{...a[0],track:60,start:1});assert.deepEqual(starts(x),[0,5]);const audio=m.sortedTrack(x,60);assert(audio[1].start>=audio[0].start+audio[0].duration);
const gapped=[clip('a',2,3),clip('b',10,5),clip('c',30,2)];x=m.compact(gapped,0);assert.deepEqual(starts(x),[2,5,10]);
x=m.place(gapped,{...gapped[0],start:12},{insert:true,magnetic:false});let track=m.sortedTrack(x,0);for(let i=1;i<track.length;i++)assert(track[i].start>=track[i-1].start+track[i-1].duration);assert.equal(x.find(c=>c.id==='c').start,30);
x=m.place(a,{...a[1],start:1},{insert:false,magnetic:false});assert.equal(x.find(c=>c.id==='b').start,1);assert.equal(x.find(c=>c.id==='c').start,8);
assert.equal(m.snapMove(5.1,2.8,[8],.2),5.2);assert.equal(m.snapMove(5,3,[5,8.1],.2),5);assert.equal(m.snapTime(4.92,[0,5,5.1],.15),5);
// Reordering and resizing arbitrary valid clips must never overlap on affected tracks.
let seed=91;const rnd=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296};
for(let test=0;test<300;test++){
 const clips=[];let cursor=0;for(let i=0;i<8;i++){const duration=.1+rnd()*8;clips.push(clip('id'+i,cursor,duration));cursor+=duration+rnd()*3}
 const before=JSON.stringify(clips),index=Math.floor(rnd()*clips.length),changed={...clips[index],start:rnd()*cursor};
 for(const magnetic of [true,false]){const result=m.place(clips,changed,{insert:true,magnetic}),sorted=m.sortedTrack(result,0);assert.equal(new Set(result.map(c=>c.id)).size,clips.length);for(let i=1;i<sorted.length;i++)assert(sorted[i].start>=sorted[i-1].start+sorted[i-1].duration-1e-9);assert.equal(JSON.stringify(clips),before)}
}
console.log('Magnetic reorder, ripple trim, cross-track insertion, snapping and 600 randomized no-overlap cases passed');
