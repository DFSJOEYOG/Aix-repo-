const assert=require('node:assert/strict');const fs=require('node:fs'),vm=require('node:vm');const {createCanvas}=require('@napi-rs/canvas');
const html=fs.readFileSync('web/index.html','utf8');const ids=[...html.matchAll(/id="([^"]+)"/g)].map(x=>x[1]);
function el(id){return {id,value:'',disabled:false,hidden:false,children:[],classList:{toggle(){},add(){},remove(){}},setAttribute(){},append(...items){this.children.push(...items)},replaceChildren(){this.children=[]},click(){return this.onclick?.()},dispatchEvent(){return this.oninput?.()},getContext(){throw Error('not canvas')}};}
const els=Object.fromEntries(ids.map(id=>[id,el(id)]));els.photo=createCanvas(1,1);els.mask=createCanvas(1,1);for(const name of ['photo','mask']){els[name].classList={toggle(){},add(){},remove(){}};els[name].getBoundingClientRect=()=>({left:0,top:0,width:100,height:80});}
for(const name of ['target','strength','color','opacity','brush','remove-brush','clone-brush','reshape-brush','reshape-amount','brightness','contrast','saturation','ratio','edge'])els[name].value={target:'1920',strength:'.5',color:'#ff0000',opacity:'.6',brush:'5','remove-brush':'5','clone-brush':'5','reshape-brush':'12','reshape-amount':'20',brightness:'1',contrast:'1',saturation:'1',ratio:'1:1',edge:'1200'}[name];
const buttons=['enhance','color','remove','clone','reshape','tone','crop','resize'].map(v=>Object.assign(el(v),{dataset:{tool:v}}));const panels=buttons.map(b=>els[b.dataset.tool+'-panel']);
const doc={getElementById:id=>els[id],querySelectorAll:selector=>selector==='#tools button'?buttons:selector==='.panel'?panels:[],createElement:tag=>tag==='canvas'?createCanvas(1,1):el(tag)};
const sandbox={document:doc,window:{},URL:{createObjectURL(){return 'blob:test'},revokeObjectURL(){}},Blob,console,requestAnimationFrame:fn=>setTimeout(fn,0),setTimeout,Event:function(){},Image:function(){}};
sandbox.window=sandbox;vm.createContext(sandbox);vm.runInContext(fs.readFileSync('web/operations.js','utf8'),sandbox);vm.runInContext(fs.readFileSync('web/commands.js','utf8'),sandbox);vm.runInContext(fs.readFileSync('web/editor.js','utf8'),sandbox);
const fixture=createCanvas(100,80);fixture.getContext('2d').fillRect(0,0,100,80);fixture.toBlob=function(cb){cb(new Blob([this.toBuffer('image/png')],{type:'image/png'}))};
for(const c of [els.photo,els.mask])c.toBlob=fixture.toBlob;
(async()=>{vm.runInContext('setInput(fixture)',Object.assign(sandbox,{fixture}));assert.equal(els.apply.disabled,false);
 els.command.value='make 4k';els['chat-form'].onsubmit({preventDefault(){}});
 await new Promise(r=>setTimeout(r,5000));console.log('status',els.status.textContent,'batch',els['batch-status'].textContent);assert.equal(vm.runInContext('result.image.width',sandbox),3840);assert.equal(els.download.hidden,false);
 els.command.value='remove phone';els['chat-form'].onsubmit({preventDefault(){}});assert.equal(vm.runInContext('tool',sandbox),'remove');assert.match(els.status.textContent,/Brush over phone/);
 els.command.value='change hair color';els['chat-form'].onsubmit({preventDefault(){}});assert.equal(vm.runInContext('tool',sandbox),'color');assert.match(els.status.textContent,/Choose the color swatch/);
 console.log('Command flow passes: make 4k applies, remove phone and change hair color activate brushes');})().catch(e=>{console.error(e);process.exitCode=1});
