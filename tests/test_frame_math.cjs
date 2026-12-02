const assert=require('assert'),f=require('../dist/frame-utils.js');
for(const [mode,size]of Object.entries(f.presets)){const got=f.size(mode,16,9,1280,720,'mp4');assert.deepEqual([got.width,got.height],size);const web=f.size(mode,16,9,1280,720);assert.equal(Math.max(web.width,web.height),1280);assert(Math.abs(web.width/web.height-size[0]/size[1])<.01)}
assert.deepEqual(f.size('custom',3,2,1280,720,'mp4'),{width:1920,height:1280});assert.deepEqual(f.size('original',16,9,721,1281,'mp4'),{width:720,height:1280});
assert.throws(()=>f.ratio('custom',1,100));assert.throws(()=>f.ratio('custom',0,9));
const contain=f.rect(1920,1080,1080,1920,'contain'),cover=f.rect(1920,1080,1080,1920,'cover');assert.equal(contain.width,1080);assert(contain.y>0);assert.equal(cover.height,1920);assert(cover.x<0);console.log('Frame math tests passed');
