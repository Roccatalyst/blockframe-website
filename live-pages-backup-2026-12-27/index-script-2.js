const dialog=document.getElementById('player'), full=document.getElementById('full-video');
const status=document.getElementById('player-status'),direct=document.getElementById('video-direct'),youtube=document.getElementById('youtube-player');
let opener=null;
document.querySelectorAll('[data-video]').forEach(b=>b.addEventListener('click',()=>{
 opener=b;document.querySelectorAll('.loop').forEach(v=>v.pause());
 document.getElementById('player-title').textContent=b.dataset.title;
 status.textContent='';
 if(b.dataset.video==='every-lie'){
  full.hidden=true;youtube.hidden=false;
  const frame=document.createElement('iframe');
  frame.src='https://www.youtube-nocookie.com/embed/PGeiuYFGBtk?autoplay=1';
  frame.title=b.dataset.title;frame.allow='accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share';frame.allowFullscreen=true;
  youtube.replaceChildren(frame);direct.href='https://www.youtube.com/watch?v=PGeiuYFGBtk';
  dialog.showModal();return;
 }
 full.hidden=false;youtube.hidden=true;full.src='media/'+b.dataset.video+'.mp4';direct.href=full.src;
 dialog.showModal();full.play().catch(()=>{if(dialog.open&&!full.error)status.textContent='Press play in the video controls to start.';});
}));
full.addEventListener('error',()=>{if(dialog.open)status.textContent='Video could not load. Try opening the video file.';});
full.addEventListener('playing',()=>{status.textContent='';});
document.getElementById('close-player').onclick=()=>dialog.close();
const motion=matchMedia('(prefers-reduced-motion: reduce)');
const saveData=Boolean(navigator.connection&&navigator.connection.saveData);
let paused=motion.matches||saveData;
const toggle=document.getElementById('motion-toggle');
const videos=[...document.querySelectorAll('.loop')], visible=new Set();
function refresh(){toggle.textContent=paused?'Play previews':'Pause previews';toggle.setAttribute('aria-label',paused?'Play video previews':'Pause video previews');
 videos.forEach(v=>{if(!paused&&!dialog.open&&!document.hidden&&visible.has(v)){if(!v.getAttribute('src'))v.src=v.dataset.src;v.play().catch(()=>{});}else v.pause();});}
dialog.addEventListener('close',()=>{full.pause();full.removeAttribute('src');full.load();youtube.replaceChildren();youtube.hidden=true;full.hidden=false;refresh();if(opener)opener.focus();});
toggle.onclick=()=>{paused=!paused;refresh();};
motion.addEventListener('change',e=>{if(e.matches){paused=true;refresh();}});
document.addEventListener('visibilitychange',refresh);
if('IntersectionObserver' in window){let observer=new IntersectionObserver(entries=>{entries.forEach(e=>e.isIntersecting?visible.add(e.target):visible.delete(e.target));refresh();},{threshold:.2});videos.forEach(v=>observer.observe(v));}
else{videos.forEach(v=>visible.add(v));}
refresh();
