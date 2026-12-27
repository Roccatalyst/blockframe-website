'use strict';
const $=id=>document.getElementById(id);
const assets={}; let refURL='',outURL='',scenes=[],frame=0,recording=false,recorder=null,busy=false;
const canvas=$('stage'),ctx=canvas.getContext('2d');
function status(id,s){$(id).textContent=s}
function stop(){cancelAnimationFrame(frame);if(recording&&recorder&&recorder.state==='recording')recorder.stop()}
async function loadImages(key){const files=Array.from($(key).files);if(!files.length){assets[key]=[];draw(0);return}
 if(files.length>12||files.some(f=>f.size>20*1024*1024||!['image/png','image/jpeg','image/webp'].includes(f.type))){status('asset-status','Choose up to 12 PNG, JPEG or WebP images under 20 MB each.');return}
 try{let images=await Promise.all(files.map(f=>new Promise((resolve,reject)=>{let url=URL.createObjectURL(f),im=new Image();im.onload=()=>{URL.revokeObjectURL(url);resolve({im,name:f.name})};im.onerror=()=>{URL.revokeObjectURL(url);reject(Error('Could not decode '+f.name))};im.src=url})));assets[key]=images;status('asset-status',key+': '+images.length+' image(s) loaded.');showScenes();draw(0)}catch(e){status('asset-status',e.message)}}
['cast','town','prop'].forEach(k=>$(k).addEventListener('change',()=>loadImages(k)));
$('ref').onchange=()=>{stop();const f=$('ref').files[0];const v=$('ref-player');if(refURL)URL.revokeObjectURL(refURL);refURL='';v.removeAttribute('src');v.hidden=true;
 if(!f)return;if(!f.type.startsWith('video/')||f.size>200*1024*1024){status('asset-status','Choose a video under 200 MB.');return}
 refURL=URL.createObjectURL(f);v.src=refURL;v.hidden=false;v.onloadedmetadata=()=>status('asset-status',Number.isFinite(v.duration)?'Reference loaded · '+v.duration.toFixed(1)+' seconds.':'Video duration unavailable.');v.onerror=()=>status('asset-status','This video format could not be decoded.');};
function seek(v,t){return new Promise((resolve,reject)=>{if(Math.abs(v.currentTime-t)<0.01&&v.readyState>=2){resolve();return}
 const timer=setTimeout(()=>{cleanup();reject(Error('Video seeking timed out.'))},4000);
 function cleanup(){clearTimeout(timer);v.removeEventListener('seeked',done);v.removeEventListener('error',fail)}
 function done(){cleanup();resolve()}function fail(){cleanup();reject(Error('Video decoding failed.'))}
 v.addEventListener('seeked',done,{once:true});v.addEventListener('error',fail,{once:true});v.currentTime=t;
})}
$('suggest').onclick=async()=>{const v=$('ref-player');if(!refURL||!Number.isFinite(v.duration)||v.duration<=0){status('asset-status','Load a playable reference video first.');return}
 if(busy)return;busy=true;$('suggest').disabled=true;v.pause();
 try{const c=document.createElement('canvas');c.width=32;c.height=32;const x=c.getContext('2d',{willReadFrequently:true});const duration=Math.min(v.duration,60);let prev=null,points=[0],last=0;
 for(let t=0;t<duration;t+=1){await seek(v,Math.min(t,Math.max(0,v.duration-.05)));x.drawImage(v,0,0,32,32);let data=x.getImageData(0,0,32,32).data;
 if(prev){let diff=0;for(let i=0;i<data.length;i+=4)diff+=Math.abs(data[i]-prev[i])+Math.abs(data[i+1]-prev[i+1])+Math.abs(data[i+2]-prev[i+2]);diff/=32*32*3;
 if(diff>30&&t-last>=2&&points.length<8){points.push(t);last=t}}
 prev=new Uint8ClampedArray(data)}
 $('cuts').value=points.join(', ');status('asset-status','Suggested '+points.length+' scene starts from the first '+Math.round(duration)+' seconds. Review them before building.');
 }catch(e){status('asset-status',e.message)}finally{busy=false;$('suggest').disabled=false}};
function parseCuts(s){if(!s.trim())return [0,4,8,12,16];let a=s.split(',').map(x=>Number(x.trim()));if(a.some(x=>!Number.isFinite(x)||x<0||x>60)||a[0]!==0||a.length>12||a.some((x,i)=>i>0&&x<=a[i-1]))throw Error('Use up to 12 increasing times starting at 0, within 60 seconds.');return a}
function showScenes(){const host=$('scenes');host.replaceChildren();scenes.forEach((s,i)=>{const box=document.createElement('div');box.className='scene';const h=document.createElement('h3');h.textContent='Scene '+(i+1)+' · '+s.duration+'s';box.append(h);
 for(const [key,label] of [['action','Visible action'],['caption','Narration / caption']]){const l=document.createElement('label');l.textContent=label;const input=document.createElement('textarea');input.value=s[key];input.maxLength=240;input.oninput=()=>{s[key]=input.value;draw(0)};l.append(input);box.append(l)}
 for(const [key,label] of [['cast','Character'],['town','Location']]){if(!assets[key]?.length)continue;const l=document.createElement('label');l.textContent=label;const select=document.createElement('select');assets[key].forEach((a,j)=>{let o=document.createElement('option');o.value=j;o.textContent=a.name;select.append(o)});select.value=s[key]||0;select.onchange=()=>{s[key]=Number(select.value);draw(0)};l.append(select);box.append(l)}
 const motionLabel=document.createElement('label');motionLabel.textContent='Character motion';const motion=document.createElement('select');
 for(const [value,name] of [['walk','Walk across'],['react','React in place'],['still','Hold pose'],['approach','Move closer']]){let o=document.createElement('option');o.value=value;o.textContent=name;motion.append(o)}
 motion.value=s.motion||'walk';motion.onchange=()=>{s.motion=motion.value;draw(0)};motionLabel.append(motion);box.append(motionLabel);
 if(assets.cast?.length>1){const l=document.createElement('label');l.className='check-row';const check=document.createElement('input');check.type='checkbox';check.checked=!!s.partner;check.onchange=()=>{s.partner=check.checked;draw(0)};l.append(check,document.createTextNode('Show a second character'));box.append(l)}
 host.append(box)})}
$('build').onclick=()=>{if(recording)return;stop();const topic=$('topic').value.trim(),lead=$('lead').value.trim()||'The lead',rule=$('rule').value.trim(),goal=$('goal').value.trim();if(!topic){status('build-status','Enter a new topic first.');return}
 try{let cuts=parseCuts($('cuts').value);let end=Math.min(65,cuts.at(-1)+4);if(refURL&&Number.isFinite($('ref-player').duration))end=Math.min(65,Math.max(cuts.at(-1)+1,Math.min(60,$('ref-player').duration)));
 const beats=[['Hook',topic],['Rule',rule||'Discover how the new world rule works.'],['Consequence',lead+' tries a solution and the problem grows.'],['Attempt',lead+' tests the rule again.'],['Payoff',goal||'Resolve the problem using the rule.']];
 scenes=cuts.map((t,i)=>{let b=beats[Math.min(4,Math.floor(i*5/cuts.length))];return {start:t,duration:Math.round(((cuts[i+1]??end)-t)*10)/10,action:b[0]+': '+b[1],caption:b[1]}});
 showScenes();draw(0);status('build-status','Draft built from a five-beat template. Edit the scenes to fit your story.');
 }catch(e){status('build-status',e.message)}};
function draw(t){const W=canvas.width,H=canvas.height;ctx.fillStyle='#23163e';ctx.fillRect(0,0,W,H);
 let current=scenes.find(s=>t>=s.start&&t<s.start+s.duration)||scenes[0];
 if(assets.town?.length){let im=(assets.town[current?.town||0]||assets.town[0]).im,scale=Math.max(W/im.width,H/im.height);ctx.drawImage(im,(W-im.width*scale)/2,(H-im.height*scale)/2,im.width*scale,im.height*scale)}
 else{ctx.fillStyle='#7161a8';ctx.fillRect(0,0,W,H*.55);ctx.fillStyle='#493864';for(let i=0;i<7;i++)ctx.fillRect(i*85,280-(i%3)*38,72,230+(i%3)*38);ctx.fillStyle='#38694f';ctx.fillRect(0,510,W,450)}
 let s=scenes.find(s=>t>=s.start&&t<s.start+s.duration)||scenes[0];let progress=s?Math.max(0,t-s.start):0;let phase=s?Math.min(1,progress/Math.max(.1,s.duration)):0,motion=s?.motion||'walk';
 let x=motion==='walk'?120+300*phase:270,y=620-(motion==='react'?Math.abs(Math.sin(progress*8))*28:motion==='walk'?Math.abs(Math.sin(progress*5))*14:0);
 let size=motion==='approach'?.7+.6*phase:1;
 if(assets.cast?.length){let im=(assets.cast[s?.cast||0]||assets.cast[0]).im,scale=Math.min(240/im.width,410/im.height)*size;ctx.drawImage(im,x-im.width*scale/2,y-im.height*scale/2,im.width*scale,im.height*scale);
 if(s?.partner&&assets.cast.length>1){let other=assets.cast[((s.cast||0)+1)%assets.cast.length].im,k=Math.min(145/other.width,300/other.height);ctx.drawImage(other,20,660-other.height*k,other.width*k,other.height*k)}}
 else{ctx.fillStyle='#e9b17e';ctx.fillRect(x-48,y-150,96,90);ctx.fillStyle='#9266df';ctx.fillRect(x-58,y-60,116,120);ctx.fillStyle='#252139';ctx.fillRect(x-55,y+60,48,90);ctx.fillRect(x+7,y+60,48,90);ctx.fillStyle='#262034';ctx.fillRect(x-27,y-113,12,14);ctx.fillRect(x+15,y-113,12,14)}
 if(assets.prop?.length&&s){let im=assets.prop[0].im,k=Math.min(100/im.width,100/im.height);ctx.drawImage(im,390,550,im.width*k,im.height*k)}
 if(s){ctx.fillStyle='#140e24d9';ctx.fillRect(0,740,W,220);ctx.font='bold 26px system-ui';ctx.fillStyle='#aaffc3';ctx.fillText(s.action.split(':')[0].slice(0,28),24,780);ctx.font='bold 30px system-ui';ctx.fillStyle='white';let lines=[],line='';for(let word of s.caption.split(/\s+/)){if(ctx.measureText(line+' '+word).width>490&&line){lines.push(line);line=word}else line+=(line?' ':'')+word}lines.push(line);lines.slice(0,4).forEach((l,i)=>ctx.fillText(l,24,823+i*34))}
}
function run(render){if(!scenes.length){status('render-status','Build scenes first.');return}if(recording)return;stop();const duration=scenes.at(-1).start+scenes.at(-1).duration;
 if(render){if(!canvas.captureStream||typeof MediaRecorder==='undefined'){status('render-status','Video recording is unavailable in this browser. Download the scene plan instead.');return}
 try{let stream=canvas.captureStream(24);let type=['video/webm;codecs=vp9','video/webm;codecs=vp8','video/webm','video/mp4'].find(t=>MediaRecorder.isTypeSupported(t));if(!type){stream.getTracks().forEach(t=>t.stop());throw Error('No supported recording format.')}
 recorder=new MediaRecorder(stream,{mimeType:type});let chunks=[];recorder.ondataavailable=e=>{if(e.data.size)chunks.push(e.data)};recording=true;
 recorder.onstop=()=>{stream.getTracks().forEach(t=>t.stop());recording=false;$('render').disabled=false;if(chunks.length){if(outURL)URL.revokeObjectURL(outURL);outURL=URL.createObjectURL(new Blob(chunks,{type}));let a=$('download');a.href=outURL;a.download='blockframe-draft.'+(type.includes('mp4')?'mp4':'webm');a.hidden=false;status('render-status','Draft video ready.')}};recorder.onerror=()=>status('render-status','Recording failed. Try another browser.');recorder.start();$('render').disabled=true;
 }catch(e){recording=false;status('render-status',e.message);return}}
 const start=performance.now();function tick(now){let t=Math.min((now-start)/1000,duration-.001);draw(t);if(t>=duration-.002){if(recording&&recorder.state==='recording')recorder.stop();return}frame=requestAnimationFrame(tick)}frame=requestAnimationFrame(tick)
}
$('play').onclick=()=>run(false);$('stop').onclick=stop;$('render').onclick=()=>run(true);
$('project').onclick=()=>{if(!scenes.length){status('render-status','Build scenes first.');return}
 let blob=new Blob([JSON.stringify({version:1,topic:$('topic').value,lead:$('lead').value,rule:$('rule').value,goal:$('goal').value,scenes},null,2)],{type:'application/json'});let u=URL.createObjectURL(blob),a=document.createElement('a');a.href=u;a.download='blockframe-scene-plan.json';a.click();setTimeout(()=>URL.revokeObjectURL(u),2000)};
draw(0);
