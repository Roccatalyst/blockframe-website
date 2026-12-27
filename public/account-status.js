fetch('/api/status',{cache:'no-store'}).then(async r=>{
 const el=document.getElementById('account-tier'),d=await r.json();
 el.textContent=r.status===401?'Sign in to see your plan.':r.ok?'Current access: '+d.tier:'Account service unavailable.';
}).catch(()=>document.getElementById('account-tier').textContent='Account service unavailable.');
