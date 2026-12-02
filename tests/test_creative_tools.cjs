const assert=require('assert'),T=require('../dist/text-tools.js'),E=require('../dist/erase-tools.js');
assert.equal(T.text('Tiếng Việt','upper'),'TIẾNG VIỆT');assert.equal(T.text('TIẾNG việt','title'),'Tiếng Việt');assert.equal(T.presets.length,14);
const ops=[],ctx={globalAlpha:1,save(){ops.push(['save'])},restore(){ops.push(['restore'])},translate(...a){ops.push(['translate',...a])},rotate(...a){ops.push(['rotate',...a])},scale(...a){ops.push(['scale',...a])},measureText:s=>({width:s.length*12}),fillText(...a){ops.push(['text',...a])},strokeText(...a){ops.push(['outline',...a])},beginPath(){},roundRect(...a){ops.push(['box',...a])},fill(){},moveTo(){},lineTo(){},stroke(){ops.push(['decoration'])},rect(){},clip(){}};
T.paint(ctx,1920,1080,'Xin chào\nBạn',{...T.defaults(),font:'Arial',size:46,color:'#fff',stroke:'#000',position:70,rotation:12,scale_x:120,scale_y:90,bg_enabled:true,underline:true,strike:true,text_case:'upper'},1);
assert(ops.some(o=>o[0]==='rotate'&&Math.abs(o[1]-Math.PI/15)<1e-9));assert(ops.some(o=>o[0]==='scale'&&o[1]===1.2&&o[2]===.9));assert(ops.some(o=>o[0]==='text'&&o[1]==='XIN CHÀO'));assert.equal(ops.filter(o=>o[0]==='box').length,1);assert.equal(ops.filter(o=>o[0]==='decoration').length,4);
for(const r of [{x:0,y:0,width:100,height:100},{x:99,y:99,width:30,height:30}]){const b=E.rect(r,320,180);assert(b.x>=1&&b.y>=1&&b.x+b.width<=318&&b.y+b.height<=178)}
const r={start:2,end:4,enabled:true};assert(!E.active(r,1));assert(E.active(r,2));assert(!E.active(r,4));assert(E.active({...r,end:0},20));assert(!E.active({...r,enabled:false},3));
console.log('Advanced canvas typography retains Unicode and transforms, background/decoration drawing, plus bounded erase regions and time toggles passed');
// Remove a burned-in bright patch using sampled boundary pixels, not a hidden DOM label.
global.state={eraseRegions:[{enabled:true,start:0,end:0,x:10,y:10,width:40,height:40,method:'delogo'}]};let reconstructed;
const pixels={save(){},restore(){},getImageData(x,y,w,h){const data=new Uint8ClampedArray(w*h*4);for(let i=0;i<data.length;i+=4){data[i]=100;data[i+1]=150;data[i+2]=100;data[i+3]=255}const center=(Math.floor(h/2)*w+Math.floor(w/2))*4;data.fill(255,center,center+4);return{width:w,height:h,data}},putImageData(image){const i=(Math.floor(image.height/2)*image.width+Math.floor(image.width/2))*4;reconstructed=Array.from(image.data.slice(i,i+4))}};
E.apply(pixels,320,180,12);assert.deepEqual(reconstructed,[100,150,100,255]);delete global.state;
console.log('Browser interpolation reconstructs selected source pixels from region boundaries');
