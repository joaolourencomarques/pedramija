
document.addEventListener('DOMContentLoaded',()=>{
 const nav=document.querySelector('.main-navigation'),toggle=document.querySelector('.menu-toggle');
 if(nav&&toggle){toggle.tabIndex=0;toggle.setAttribute('role','button');toggle.setAttribute('aria-expanded','false');const action=()=>{const v=nav.classList.toggle('toggled');toggle.setAttribute('aria-expanded',v)};toggle.addEventListener('click',action);toggle.addEventListener('keydown',e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();action()}})}
 document.querySelectorAll('a.ngg-fancybox[href]').forEach(a=>{if(!/\.(?:jpeg|jpg|png|gif|webp)$/i.test(a.getAttribute('href')))return;a.addEventListener('click',e=>{e.preventDefault();let d=document.querySelector('#lightbox-recovered');if(!d){d=document.createElement('dialog');d.id='lightbox-recovered';const img=document.createElement('img'),b=document.createElement('button');b.textContent='×';b.setAttribute('aria-label','Close');b.onclick=()=>d.close();d.append(img,b);document.body.append(d);d.addEventListener('click',ev=>{if(ev.target===d)d.close()})}d.querySelector('img').src=a.href;d.querySelector('img').alt=a.querySelector('img')?.alt||'';d.showModal()})});
});
