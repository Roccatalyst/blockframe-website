'use strict';
async function billingAction(action,plan){
 const status=document.getElementById('billing-status');if(status)status.textContent='Connecting…';
 try{
  const response=await fetch('/api/'+action,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({plan})});
  const data=await response.json();
  if(response.status===401&&data.signIn){location.assign(data.signIn);return}
  if(!response.ok||!data.url)throw Error(data.error||'Unable to connect.');
  location.assign(data.url);
 }catch(e){if(status)status.textContent=e.message||'Unable to connect.'}
}
document.querySelectorAll('[data-checkout]').forEach(b=>b.onclick=()=>billingAction('checkout',b.dataset.checkout));
document.querySelectorAll('[data-portal]').forEach(b=>b.onclick=()=>billingAction('portal'));
