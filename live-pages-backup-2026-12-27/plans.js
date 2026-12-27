'use strict';
const buttons=[...document.querySelectorAll('[data-preview]')];
function selectPreview(p){
 if(!['free','pro','plus'].includes(p))p='free';
 buttons.forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.preview===p)));
 document.getElementById('free-plan').hidden=p!=='free';
 document.getElementById('pro').hidden=p==='free';
 document.getElementById('plus').hidden=p!=='plus';
 document.getElementById('preview-status').textContent=p[0].toUpperCase()+p.slice(1)+' visitor preview selected.';
 document.getElementById('open-workspace').href='/member';
 try{sessionStorage.setItem('blockframe-preview-plan',p)}catch{}
}
buttons.forEach(b=>b.onclick=()=>selectPreview(b.dataset.preview));
let saved='free';try{saved=sessionStorage.getItem('blockframe-preview-plan')||'free'}catch{}
selectPreview(new URLSearchParams(location.search).get('plan')||saved);

const billingButtons=[...document.querySelectorAll('[data-billing]')];
function selectBilling(mode){
 const once=mode==='once';
 billingButtons.forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.billing===(once?'once':'monthly'))));
 document.getElementById('billing-summary').textContent=once?'Pro $19.99 one-time · Plus $29.99 one-time':'Pro $2.99/month · Plus $4.99/month';
}
billingButtons.forEach(b=>b.addEventListener('click',()=>selectBilling(b.dataset.billing)));
