(function(root,factory){const api=factory();if(typeof module==='object'&&module.exports)module.exports=api;else root.StoryHandoff=api})(typeof globalThis!=='undefined'?globalThis:this,function(){
 const beats=['Visual hook','World rule','Escalation','Decision','Payoff'];
 const defaults=()=>({version:1,title:'',idea:'',rule:'',cast:'',fps:30,target:60,notes:'',beats:beats.map((name,i)=>({name,seconds:[4,10,18,16,12][i],action:'',camera:'',assets:'',audio:''}))});
 function example(){let d=defaults();Object.assign(d,{title:'The runaway parcel',idea:'A delivery cart rolls away whenever someone opens a parcel.',rule:'Opening the parcel moves the cart one length forward.',cast:'Milo, courier; Bea, shopkeeper'});let rows=[
 ['A parcel lid opens and the cart rolls away.','Low wide, show lid and wheels','Cart, parcel, street','Lid click, wheel rattle'],
 ['Milo opens the lid again. The cart moves exactly one length.','Side view with clear distance','Milo, cart, parcel','Click and short roll'],
 ['The cart heads toward a fruit stand as the lid keeps bouncing open.','Track alongside the cart','Fruit stand, bouncing lid','Rattle, fruit wobble'],
 ['Bea holds the lid shut while Milo turns the front wheel.','Close-up on hands then wide','Bea, Milo, wheel','Handle squeak'],
 ['They steer the cart into the delivery bay. The parcel contains a wheel lock.','Wide reveal, hold on the lock','Delivery bay, wheel lock','Lock clicks shut']
 ];d.beats.forEach((b,i)=>{[b.action,b.camera,b.assets,b.audio]=rows[i]});return d}
 function timeline(d){let cursor=0;const fps=Number(d.fps);return d.beats.map(b=>{let start=cursor;cursor+=Math.round(Number(b.seconds)*fps);return {...b,start,end:cursor}})}
 function validate(d){let errors=[];if(!d||d.version!==1||!Array.isArray(d.beats)||d.beats.length!==5)return ['Invalid story plan format.'];
 if(![24,25,30,60].includes(Number(d.fps)))errors.push('Choose a supported frame rate.');
 if(!Number.isFinite(Number(d.target))||Number(d.target)<1||Number(d.target)>600)errors.push('Target must be 1–600 seconds.');
 d.beats.forEach((b,i)=>{if(!b||!Number.isFinite(Number(b.seconds))||Number(b.seconds)<0.1||Number(b.seconds)>600)errors.push('Beat '+(i+1)+' needs 0.1–600 seconds.')});return errors}
 function report(d){const errors=validate(d);if(errors.length)throw Error(errors.join(' '));let rows=timeline(d),total=rows.at(-1).end;
 return ['# '+(d.title||'Untitled story'),'','Idea: '+(d.idea||'To be decided'),'World rule: '+(d.rule||'To be decided'),'Cast: '+(d.cast||'To be decided'),'Frame rate: '+d.fps+' fps','Total: '+(total/d.fps).toFixed(2)+' s; '+total+' frames','Target: '+d.target+' s','','## Shot handoff',...rows.flatMap((b,i)=>['','### '+(i+1)+'. '+beats[i], 'Frames '+b.start+'–'+b.end+' (end exclusive)', 'Action: '+(b.action||'To be decided'),'Camera: '+(b.camera||'To be decided'),'Assets: '+(b.assets||'To be decided'),'Audio: '+(b.audio||'To be decided')]),'','## Continuity and open issues',d.notes||'None recorded.','','## Before animation','- [ ] Confirm the opening is visually readable.','- [ ] Check character and prop positions across cuts.','- [ ] Confirm asset permissions and unresolved tasks.','- [ ] Review the payoff against the opening.'].join('\n')}
 function sanitize(d){if(validate(d).length)throw Error('Invalid story plan.');let out=defaults();for(let k of ['title','idea','rule','cast','notes'])out[k]=typeof d[k]==='string'?d[k].slice(0,3000):'';out.fps=Number(d.fps);out.target=Number(d.target);out.beats=out.beats.map((b,i)=>{let x=d.beats[i];return {...b,seconds:Number(x.seconds),...Object.fromEntries(['action','camera','assets','audio'].map(k=>[k,typeof x[k]==='string'?x[k].slice(0,1500):'']))}});return out}
 return {beats,defaults,example,timeline,validate,report,sanitize};
});
