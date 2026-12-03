(function(){
  const box=document.getElementById('chips'); if(!box) return;
  const input=document.getElementById('ing-input'), store=document.getElementById('ing-store');
  const have=new Set();
  function add(v){v=v.trim().toLowerCase(); if(!v||have.has(v)||have.size>=15) return; have.add(v);
    const c=document.createElement('span'); c.className='chip'; c.textContent=v+' ';
    const x=document.createElement('button'); x.type='button'; x.setAttribute('aria-label','Remove '+v); x.textContent='×';
    x.onclick=()=>{have.delete(v);c.remove();h.remove();document.querySelectorAll('[data-s="'+v+'"]').forEach(e=>e.classList.remove('on'))};
    c.appendChild(x); box.appendChild(c);
    const h=document.createElement('input'); h.type='hidden'; h.name='ingredients'; h.value=v; store.appendChild(h);
    document.querySelectorAll('[data-s="'+v+'"]').forEach(e=>e.classList.add('on'));}
  input.addEventListener('keydown',e=>{if(e.key==='Enter'||e.key===','){e.preventDefault();add(input.value.replace(',',''));input.value='';}});
  document.getElementById('add-btn').onclick=()=>{add(input.value);input.value='';input.focus();};
  document.querySelectorAll('[data-s]').forEach(e=>e.onclick=()=>add(e.dataset.s));
  document.getElementById('gen-form').addEventListener('submit',e=>{
    if(input.value.trim()) add(input.value);
    if(!have.size){e.preventDefault();input.focus();input.classList.add('is-invalid');return;}
    const b=document.getElementById('gen-btn'); b.disabled=true; b.textContent='Cooking up your recipe…';});
})();
