// Public links only. Add confirmed official URLs when available.
const officialLinks={youtube:'https://www.youtube.com/@itszoop',tiktok:'https://www.tiktok.com/@itszoop',instagram:'https://www.instagram.com/itszoopofficial/',discord:''};
const labels={youtube:'YouTube',tiktok:'TikTok',instagram:'Instagram',discord:'Discord'};
document.querySelectorAll('[data-social]').forEach(el=>{let k=el.dataset.social,url=officialLinks[k];let p=document.createElement('p');if(url&&url.startsWith('https://')){let a=document.createElement('a');a.href=url;a.textContent=labels[k]+' ↗';a.target='_blank';a.rel='noopener noreferrer';p.append(a)}else p.textContent=labels[k]+' · Link coming soon';el.append(p)});
