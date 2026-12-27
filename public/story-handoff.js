'use strict';
const H=StoryHandoff,$=id=>document.getElementById(id);
let plan=H.defaults();
const fields=['title','idea','rule','cast','fps','target','notes'];
function read(){for(const k of fields)plan[k]=['fps','target'].includes(k)?Number($(k).value):$(k).value;return plan}
function render(){for(const k of fields)$(k).value=plan[k];let host=$('beat-list');host.replaceChildren();
 plan.beats.forEach((b,i)=>{let section=document.createElement('div');section.className='panel beat-card';let title=document.createElement('h3');title.textContent=(i+1)+'. '+H.beats[i];section.append(title);
 let range=document.createElement('p');range.id='range-'+i;section.append(range);let grid=document.createElement('div');grid.className='beat-grid';
 for(const [key,label] of [['seconds','Duration (seconds)'],['action','Visible action'],['camera','Camera and framing'],['assets','Required assets'],['audio','Dialogue and sound']]){
 let wrap=document.createElement('div'),l=document.createElement('label'),input=document.createElement(key==='seconds'?'input':'textarea');l.textContent=label;input.id='beat-'+i+'-'+key;l.htmlFor=input.id;input.value=b[key];if(key==='seconds'){input.type='number';input.min='.1';input.max='600';input.step='any'}else input.maxLength=1500;
 input.oninput=()=>{b[key]=key==='seconds'?Number(input.value):input.value;update()};wrap.append(l,input);grid.append(wrap)}
 section.append(grid);host.append(section)});update()}
function update(){read();let errors=H.validate(plan);if(errors.length){$('timeline').textContent=errors.join(' ');plan.beats.forEach((_,i)=>$('range-'+i).textContent='Check duration and frame rate.');return}
 let rows=H.timeline(plan),total=rows.at(-1).end,delta=total/plan.fps-plan.target;
 rows.forEach((b,i)=>$('range-'+i).textContent='Frames '+b.start+'–'+b.end+' (end exclusive)');
 $('timeline').textContent=(total/plan.fps).toFixed(2)+' seconds · '+total+' frames · '+(Math.abs(delta)<.005?'on target':Math.abs(delta).toFixed(2)+' s '+(delta>0?'over':'under')+' target')}
function download(name,content,type){let u=URL.createObjectURL(new Blob([content],{type})),a=document.createElement('a');a.href=u;a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(u),2000)}
fields.forEach(k=>$(k).addEventListener('input',update));
$('example').onclick=()=>{if(!confirm('Replace the current plan with the fictional example?'))return;plan=H.example();render();$('status').textContent='Example loaded.'};
$('reset').onclick=()=>{if(!confirm('Clear the current plan?'))return;plan=H.defaults();render();$('status').textContent='Blank plan ready.'};
$('download').onclick=()=>{try{read();download('blockframe-story-brief.md',H.report(plan),'text/markdown');$('status').textContent='Brief downloaded.'}catch(e){$('status').textContent=e.message}};
$('save').onclick=()=>{try{read();let e=H.validate(plan);if(e.length)throw Error(e.join(' '));download('blockframe-story-plan.json',JSON.stringify(plan,null,2),'application/json');$('status').textContent='JSON downloaded.'}catch(e){$('status').textContent=e.message}};
$('import').onchange=async e=>{let file=e.target.files[0];if(!file)return;try{if(file.size>100000)throw Error('File must be under 100 KB.');let next=H.sanitize(JSON.parse(await file.text()));if(confirm('Replace the current plan with this file?')){plan=next;render();$('status').textContent='Plan restored.'}}catch(err){$('status').textContent='Could not restore plan. '+err.message}finally{e.target.value=''}};
render();
