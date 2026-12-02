const fs=require('fs'),vm=require('vm'),assert=require('assert');
function boot(child=false){
 const nodes={},selectors={},events={},opened=[],sent=[],received=[];let capture=0;
 class El{constructor(id){this.id=id;this.children=[];this.hidden=false;this.value='';this.style={setProperty(k,v){this[k]=v}};this.classList={values:new Set(),add(...v){v.forEach(x=>this.values.add(x))},remove(v){this.values.delete(v)},toggle(k,v){v?this.values.add(k):this.values.delete(k)}};this.attrs={};this.handlers={}}
 set innerHTML(html){this.html=html;for(const m of html.matchAll(/id="([^"]+)"/g)){assert(!nodes[m[1]],'duplicate dynamic id '+m[1]);nodes[m[1]]=new El(m[1])}}
 append(...items){for(const e of items){if(e.parent)e.parent.children=e.parent.children.filter(x=>x!==e);this.children.push(e);e.parent=this}}
 prepend(e){this.children.unshift(e);e.parent=this}insertBefore(e){this.append(e)}setAttribute(k,v){this.attrs[k]=v}addEventListener(k,f){this.handlers[k]=f}removeEventListener(k){delete this.handlers[k]}setPointerCapture(){}click(){this.onclick?.()} }
 const $=id=>nodes[id]||(nodes[id]=new El(id));for(const q of ['.setup','.preview-panel','main','.editor-grid','.frame-controls','.edit-options','.projectbar','.breadcrumb'])selectors[q]=new El(q);
 const document={body:new El('body'),createElement:()=>new El(),querySelector:q=>selectors[q],title:''};const localStorage={getItem:()=>null,setItem(){}};
 const detached={closed:false,postMessage:(...v)=>sent.push(v),focus(){this.focused=true}},opener={closed:false,postMessage:(...v)=>sent.push(v)};
 const win={opener:child?opener:null,VideoEditor:{pause(){},draw(){},captureWorkspace(){capture++;return{version:1,state:{editor:{clips:[]}},assets:[]}},async receiveWorkspace(p){received.push(p)}},addEventListener:(k,f)=>events[k]=f,open:(...args)=>{opened.push(args);return detached}};
 const c={window:win,document,$,localStorage,innerWidth:1600,innerHeight:1000,location:{href:'https://example.test/?'+(child?'editor=1&handoff=child-token':''),origin:'https://example.test',search:child?'?editor=1&handoff=child-token':''},crypto:{randomUUID:()=> 'test-token'},URL,URLSearchParams,ResizeObserver:class{observe(){}},requestAnimationFrame:f=>f(),setAspect(){}};
 vm.createContext(c);vm.runInContext(fs.readFileSync('dist/workspace.js','utf8'),c);return{c,nodes,selectors,events,opened,sent,received,detached,opener,get capture(){return capture}};
}
(async()=>{
 const r=boot();assert(r.c.document.body.classList.values.has('studio-layout'));assert(r.nodes.studioBin.children.includes(r.selectors['.setup']));assert(r.nodes.studioMonitor.children.includes(r.selectors['.preview-panel']));assert(r.nodes.studioProperties.children.includes(r.nodes.clipInspector));assert(r.nodes.studioTimeline.children.includes(r.nodes.editWorkspace));
 r.nodes.workspaceLeftGrip.onkeydown({key:'ArrowRight',preventDefault(){}});assert.equal(r.c.window.StudioWorkspace.layout.left,330);
 r.nodes.workspaceToggleBin.onclick();assert.equal(r.c.window.StudioWorkspace.layout.bin,false);r.nodes.workspaceReset.onclick();assert.equal(r.c.window.StudioWorkspace.layout.bin,true);
 r.nodes.workspaceOpenMode.value='window';r.nodes.workspaceDetach.onclick();assert(r.opened[0][2].includes('popup=yes'));assert(r.opened[0][0].includes('handoff=test-token'));
 const message={channel:'revoice-workspace-v1',token:'test-token',type:'ready'};
 await r.events.message({origin:'https://wrong.test',source:r.detached,data:message});assert.equal(r.capture,0);
 await r.events.message({origin:'https://example.test',source:{},data:message});assert.equal(r.capture,0);
 await r.events.message({origin:'https://example.test',source:r.detached,data:message});assert.equal(r.capture,1);assert.equal(r.sent[0][0].type,'project');assert.equal(r.sent[0][1],'https://example.test');
 await r.events.message({origin:'https://example.test',source:r.detached,data:{...message,type:'return',payload:{revision:2}}});assert.equal(r.received.length,0);assert.equal(r.nodes.workspaceAccept.hidden,false);await r.nodes.workspaceAccept.onclick();assert.equal(r.received[0].revision,2);
 const child=boot(true);assert.equal(child.sent[0][0].type,'ready');assert.equal(child.nodes.workspaceReturn.hidden,false);await child.events.message({origin:'https://example.test',source:child.opener,data:{channel:'revoice-workspace-v1',token:'child-token',type:'project',payload:{revision:3}}});assert.equal(child.received[0].revision,3);
 // Run the actual snapshot function with File-like source objects and secret inputs.
 const source=fs.readFileSync('dist/editor.js','utf8'),fn=source.slice(source.indexOf('function captureWorkspace()'),source.indexOf('async function receiveWorkspace'));
 const file={name:'source.mp4',bytes:[1,2,3]},state={editor:{version:2,clips:[{id:'a'}]},captions:[{text:'Hello'}]},values=[{id:'rewriteApiKey',type:'password',value:'secret'},{id:'asrOpenaiKey',type:'password',value:'secret2'},{id:'videoFile',type:'file',value:'private'},{id:'outputPath',type:'text',value:'D:/private'},{id:'fontSize',type:'number',value:'50'}];
 const c={state,structuredClone,document:{querySelectorAll:()=>values},$:()=>({value:'Project'}),pausePlayback(){},t:2,selected:'a',baseCaptions:[],sourceFile:file,video:{src:'blob:source'},engineVideo:null,dubFile:null,voiceAudio:{getAttribute:()=>null},engineDub:null,fontFile:null,engineFont:null,refFile:null,data:()=>({assets:[{id:'asset'}]}),runtime:new Map([['asset',{file,url:'blob:source'}]])};vm.createContext(c);vm.runInContext(fn+';result=captureWorkspace()',c);assert(!JSON.stringify(c.result).includes('secret'));assert(!('outputPath' in c.result.controls));assert.strictEqual(c.result.assets[0].file,file);assert.equal(c.result.controls.fontSize,'50');c.result.state.captions[0].text='Edited';assert.equal(state.captions[0].text,'Hello');
 console.log('Workspace docking, resize, trusted window handoff and credential-free snapshot tests passed');
})().catch(e=>{console.error(e);process.exit(1)});
