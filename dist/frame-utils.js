'use strict';
const FrameMath={
  presets:{'16/9':[1920,1080],'9/16':[1080,1920],'1/1':[1080,1080],'4/5':[1080,1350],'4/3':[1440,1080],'21/9':[2520,1080]},
  ratio(mode,num=16,den=9,sw=1920,sh=1080){let r;if(mode==='original')r=sw/sh;else if(mode==='custom'){if(!Number.isInteger(num)||!Number.isInteger(den)||num<1||den<1||num>100||den>100)throw Error('Tỷ lệ tùy chỉnh cần số nguyên từ 1 đến 100.');r=num/den;if(r<.1||r>10)throw Error('Tỷ lệ tùy chỉnh cần nằm trong khoảng 1:10 đến 10:1.')}else{const p=this.presets[mode];if(!p)throw Error('Tỷ lệ video không hợp lệ.');r=p[0]/p[1]}if(!Number.isFinite(r)||r<=0)throw Error('Chưa xác định được tỷ lệ video.');return r},
  size(mode,num=16,den=9,sw=1920,sh=1080,target='webm'){const r=this.ratio(mode,num,den,sw,sh),even=v=>Math.max(2,Math.round(v/2)*2);if(target==='mp4'){if(mode==='original')return{width:Math.max(2,Math.floor(sw/2)*2),height:Math.max(2,Math.floor(sh/2)*2)};if(this.presets[mode])return{width:this.presets[mode][0],height:this.presets[mode][1]}}const max=target==='mp4'?1920:1280;return r>=1?{width:max,height:even(max/r)}:{width:even(max*r),height:max}},
  rect(sw,sh,w,h,fit='contain'){const k=(fit==='cover'?Math.max:Math.min)(w/sw,h/sh);return{x:(w-sw*k)/2,y:(h-sh*k)/2,width:sw*k,height:sh*k}}
};
if(typeof module!=='undefined')module.exports=FrameMath;
