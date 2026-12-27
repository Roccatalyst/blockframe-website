'use strict';
const main=document.querySelector('main');
if(main){
 if(!main.id)main.id='main-content';
 main.tabIndex=-1;
 const skip=document.createElement('a');skip.className='skip-link';skip.href='#'+main.id;skip.textContent='Skip to content';
 document.body.prepend(skip);
 skip.addEventListener('click',()=>main.focus());
}
document.querySelectorAll('header nav').forEach((nav,index)=>{
 const brand=nav.querySelector('.brand');if(!brand)return;
 const links=document.createElement('div');links.className='nav-links';links.id='navigation-links-'+index;
 [...nav.childNodes].filter(n=>n!==brand).forEach(n=>links.append(n));
 const button=document.createElement('button');button.type='button';button.className='nav-toggle';button.textContent='Menu';button.setAttribute('aria-controls',links.id);
 nav.append(button,links);nav.dataset.menuReady='';
 const narrow=matchMedia('(max-width:700px)');let open=false;
 function sync(){links.hidden=narrow.matches&&!open;button.setAttribute('aria-expanded',String(narrow.matches&&open));}
 button.addEventListener('click',()=>{open=!open;sync()});
 nav.addEventListener('keydown',e=>{if(e.key==='Escape'&&narrow.matches&&open){open=false;sync();button.focus()}});
 links.addEventListener('click',e=>{if(e.target.closest('a')&&narrow.matches){open=false;sync();}});
 narrow.addEventListener('change',()=>{open=false;sync()});sync();
});
