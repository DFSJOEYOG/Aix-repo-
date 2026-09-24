'use strict';
const $=id=>document.getElementById(id);
let tool='enhance',source=null,sourceURL=null,result=null,showingBefore=false,strokes=[],drawing=null,busy=false,stop=false,files=[],enabled=new Set(),loadVersion=0,aiAvailable=false,aiIssue='Model not connected';
const photo=$('photo'),mask=$('mask'),ctx=photo.getContext('2d'),mctx=mask.getContext('2d');
async function api(path,options){const response=await fetch(path,options);const data=await response.json();if(!response.ok)throw Error(data.error||`Request failed (${response.status})`);return data;}
function message(text){const p=document.createElement('p');p.textContent=text;$('messages').append(p);while($('messages').children.length>4)$('messages').firstChild.remove();}
function status(text){$('status').textContent=text;}
function setBusy(value){busy=value;$('apply').disabled=value||!source||(tool==='ai_edit'&&!aiAvailable);document.querySelectorAll('#tools button').forEach(b=>{const mode=b.dataset.tool==='enhance'?'enhance':b.dataset.tool==='ai_edit'?'ai_edit':'adjust';b.disabled=value||!enabled.has(mode)||(mode==='ai_edit'&&!aiAvailable)});$('photos').disabled=value;$('use-result').disabled=value||!result;$('compare').disabled=value||!result||!result.input_url;$('stop').hidden=!value||!$('bulk').checked;if(!value)$('stop').disabled=false;mask.classList.toggle('painting',tool==='color'&&!value&&!result);}
function setTool(value){if(busy)return false;const mode=value==='enhance'?'enhance':value==='ai_edit'?'ai_edit':'adjust';if(!enabled.has(mode)){message('That tool is disabled in this site configuration.');return false;}if(mode==='ai_edit'&&!aiAvailable){message(aiIssue);return false;}tool=value;for(const button of document.querySelectorAll('#tools button'))button.setAttribute('aria-pressed',String(button.dataset.tool===tool));for(const panel of document.querySelectorAll('.panel'))panel.hidden=panel.id!==`${tool}-panel`;setBusy(false);paintMask();return true;}
for(const button of document.querySelectorAll('#tools button'))button.onclick=()=>setTool(button.dataset.tool);
for(const id of ['strength','opacity','brightness','contrast','saturation','brush'])$(id).oninput=()=>$(id+'-out').textContent=(id==='brush'?$(id).value:Math.round(Number($(id).value)*100))+'%';
function imageFrom(url){return new Promise((resolve,reject)=>{const img=new Image();img.onload=()=>resolve(img);img.onerror=()=>reject(Error('Could not decode this photo. Choose PNG or JPEG.'));img.src=url;});}
async function preview(url){const version=++loadVersion;const img=await imageFrom(url);if(version!==loadVersion)return;const scale=Math.min(1,1200/Math.max(img.width,img.height));photo.width=mask.width=Math.max(1,Math.round(img.width*scale));photo.height=mask.height=Math.max(1,Math.round(img.height*scale));ctx.drawImage(img,0,0,photo.width,photo.height);$('dimensions').textContent=`${img.width} × ${img.height} px`;$('empty').hidden=true;$('surface').hidden=false;paintMask();}
function paintMask(){mctx.clearRect(0,0,mask.width,mask.height);if(tool!=='color'||result)return;mctx.strokeStyle='rgba(190,145,255,.55)';mctx.fillStyle='rgba(190,145,255,.55)';mctx.lineCap='round';mctx.lineJoin='round';for(const stroke of strokes){const size=stroke.size*Math.min(mask.width,mask.height);mctx.lineWidth=size;mctx.beginPath();stroke.points.forEach(([x,y],i)=>{if(i)mctx.lineTo(x*mask.width,y*mask.height);else mctx.moveTo(x*mask.width,y*mask.height)});mctx.stroke();for(const [x,y] of [stroke.points[0],stroke.points.at(-1)]){mctx.beginPath();mctx.arc(x*mask.width,y*mask.height,size/2,0,Math.PI*2);mctx.fill();}}}
function point(event){const r=mask.getBoundingClientRect();return [Math.max(0,Math.min(1,(event.clientX-r.left)/r.width)),Math.max(0,Math.min(1,(event.clientY-r.top)/r.height))];}
mask.onpointerdown=event=>{if(busy||!source||result||tool!=='color')return;if(strokes.length>=100){status('Selection limit reached. Undo or clear some strokes.');return;}event.preventDefault();mask.setPointerCapture(event.pointerId);drawing={size:Number($('brush').value)/100,points:[point(event)]};strokes.push(drawing);paintMask();};
mask.onpointermove=event=>{if(!drawing)return;const count=strokes.reduce((n,s)=>n+s.points.length,0);if(count>=10000)return;drawing.points.push(point(event));paintMask();};
mask.onpointerup=mask.onpointercancel=()=>drawing=null;
$('undo-stroke').onclick=()=>{if(!busy){strokes.pop();paintMask();}};$('clear-mask').onclick=()=>{if(!busy){strokes=[];paintMask();}};
function base64(file){return new Promise((resolve,reject)=>{if(file.size>10*1024*1024)return reject(Error('Photo exceeds the 10 MB upload limit.'));const reader=new FileReader();reader.onload=()=>resolve(reader.result.split(',')[1]);reader.onerror=()=>reject(Error('Could not read photo'));reader.readAsDataURL(file);});}
async function setSource(blob){const url=URL.createObjectURL(blob);try{const img=await imageFrom(url);if(Math.max(img.width,img.height)>4096||img.width*img.height>16000000)throw Error('Photo exceeds 4096 pixels per edge or 16 megapixels.');if(blob.size>10*1024*1024)throw Error('Photo exceeds 10 MB.');await preview(url);if(sourceURL)URL.revokeObjectURL(sourceURL);sourceURL=url;source=blob;result=null;strokes=[];showingBefore=false;$('compare').textContent='Show before';$('download').hidden=true;setBusy(false);paintMask();}catch(e){URL.revokeObjectURL(url);throw e;}}
$('photos').onchange=async()=>{try{const selected=Array.from($('photos').files);if(!selected.length)return;if(selected.length>20)throw Error('Choose at most 20 photos.');if(selected.some(f=>!['image/png','image/jpeg'].includes(f.type)))throw Error('Choose PNG or JPEG photos.');await setSource(selected[0]);files=selected;$('filename').textContent=files.length===1?files[0].name:`${files.length} photos selected · first photo shown`;$('batch-status').textContent='';status('Photo ready. Choose a tool, then Apply edit.');}catch(e){status(e.message);}};
function settings(){if(tool==='enhance')return {mode:'enhance',target:Number($('target').value),strength:Number($('strength').value)};if(tool==='ai_edit')return {mode:'ai_edit',prompt:$('ai-prompt').value.trim()};const body={mode:'adjust',action:tool};if(tool==='tone')for(const key of ['brightness','contrast','saturation'])body[key]=Number($(key).value);if(tool==='crop')body.ratio=$('ratio').value;if(tool==='resize')body.edge=Number($('edge').value);if(tool==='color'){body.color=$('color').value;body.opacity=Number($('opacity').value);body.strokes=strokes;}return body;}
async function showJob(job){if(!job.image_url){status(job.error||job.state);return;}await preview(job.image_url);result=job;showingBefore=false;$('compare').textContent='Show before';$('download').href=job.image_url;$('download').download=`aix-${job.id}.png`;$('download').hidden=false;$('compare').disabled=busy||!job.input_url;$('use-result').disabled=busy;mask.classList.remove('painting');mctx.clearRect(0,0,mask.width,mask.height);status('Saved. Download it, compare it, or use the result for another edit.');}
async function history(){const jobs=await api('/api/jobs');$('history').replaceChildren();for(const job of jobs){const b=document.createElement('button');if(job.image_url){const img=document.createElement('img');img.src=job.image_url;img.alt='';img.loading='lazy';b.append(img);}const label=document.createElement('span');label.textContent=`${job.params.prompt} · ${job.state}`;b.append(label);b.onclick=()=>{if(!busy)showJob(job).catch(e=>status(e.message));};$('history').append(b);}}
async function run(blob,params){const body={...params,init_image:await base64(blob)};const job=await api('/api/jobs',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)});for(;;){const current=await api('/api/jobs/'+job.id);if(current.state==='failed')throw Error(current.error||'Edit failed');if(current.state==='completed')return current;await new Promise(resolve=>setTimeout(resolve,500));}}
$('apply').onclick=async()=>{if(busy||!source)return;if(result){status('Click “Use result for next edit”, or upload a new photo, before applying another edit.');return;}if(tool==='ai_edit'&&!aiAvailable){status(aiIssue);return;}const params=settings();if(tool==='ai_edit'&&!params.prompt){status('Enter an edit instruction first.');return;}if(tool==='color'&&!strokes.length){status('Brush over the area to recolor first.');return;}const items=tool==='enhance'&&$('bulk').checked?files:[source];if(!items.length){status('Upload photos first.');return;}setBusy(true);stop=false;let completed=0,failed=0;const errors=[];try{for(const [i,blob] of items.entries()){if(stop)break;status(`Processing photo ${i+1} of ${items.length}…`);try{const job=await run(blob,params);completed++;await showJob(job);}catch(e){failed++;errors.push(`Photo ${i+1}: ${e.message}`);} $('batch-status').textContent=`${completed} completed · ${failed} failed`; }await history();status(errors.length?errors.join(' | '):stop?'Stopped. Completed results are saved in history.':'Finished. Results are saved in history.');}catch(e){status(e.message);}finally{setBusy(false);}};
$('stop').onclick=()=>{stop=true;$('stop').disabled=true;status('Stopping after the current photo finishes.');};
$('compare').onclick=async()=>{if(!result||busy)return;try{showingBefore=!showingBefore;await preview(showingBefore?result.input_url:result.image_url);$('compare').textContent=showingBefore?'Show result':'Show before';}catch(e){status(e.message);}};
$('use-result').onclick=async()=>{if(!result||busy)return;try{const response=await fetch(result.image_url);if(!response.ok)throw Error('Could not load result');await setSource(await response.blob());files=[source];$('filename').textContent='Previous result · ready for another edit';status('Result loaded. Choose your next edit.');}catch(e){status(e.message);}};
$('chat-form').onsubmit=async event=>{
 event.preventDefault();
 if(busy)return;
 const text=$('command').value.trim();
 if(!text)return;
 const command=parseCommand(text);
 const wantsAi=!command||command.tool==='color';
 if(wantsAi){
  if(command?.needsColor){message('Tell me the new hair color, for example “change hair color to red”.');return;}
  if(!aiAvailable){message(`AI edit unavailable: ${aiIssue}`);return;}
  if(!setTool('ai_edit'))return;
  $('ai-prompt').value=text;
 }else{
  if(!setTool(command.tool))return;
  for(const [key,value] of Object.entries(command))if(key!=='tool'&&$(key)){$(key).value=value;$(key).dispatchEvent(new Event('input'));}
 }
 if(!source){message('Upload a photo, then press Apply edit to run this instruction.');return;}
 if(result){message('Use result for next edit, then send the instruction again.');return;}
 message(wantsAi?`Submitting AI edit: ${text}`:`Running ${text}…`);
 $('apply').click();
};
async function refreshAi(){
 $('refresh-ai').disabled=true;
 try{
  const data=await api('/api/ai/health');
  aiAvailable=!!data.ready;
  aiIssue=data.error||'Model not connected';
  $('ai-state').textContent=aiAvailable?`${data.name||'AI editor'} connected. First edit loads the model.`:aiIssue;
 }catch(e){aiAvailable=false;aiIssue=e.message;$('ai-state').textContent=e.message;}
 finally{$('refresh-ai').disabled=false;setBusy(busy);}
}
$('refresh-ai').onclick=refreshAi;
api('/api/tools').then(data=>{enabled=new Set(data.tools.map(t=>t.id));if(enabled.has('enhance'))setTool('enhance');else if(enabled.has('adjust'))setTool('tone');setBusy(busy);}).catch(e=>status(e.message));
history().catch(e=>status(e.message));
refreshAi();
