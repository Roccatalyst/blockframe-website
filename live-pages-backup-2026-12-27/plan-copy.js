'use strict';
document.querySelectorAll('.copy').forEach(b=>b.addEventListener('click',async()=>{
 const inside=b.closest('.inside'),pre=inside?.querySelector('pre'),feedback=inside?.querySelector('.feedback');if(!pre)return;
 try{await navigator.clipboard.writeText(pre.textContent);if(feedback)feedback.textContent='Copied.'}
 catch{let r=document.createRange();r.selectNodeContents(pre);let s=window.getSelection();s.removeAllRanges();s.addRange(r);if(feedback)feedback.textContent='Text selected. Copy it manually.'}
}));
