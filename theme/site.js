(()=>{
const P=[{"url": "/", "name": "Culture", "title": "Megan Hollyman: culture writing", "ground": "#3a0b20", "ink": "#fff0ea"}, {"url": "/ai-and-work/", "name": "AI & work", "title": "AI & work | Megan Hollyman", "ground": "#fff4ed", "ink": "#3b1c16"}, {"url": "/b2b-and-commercial/", "name": "b2b & commercial", "title": "b2b & commercial | Megan Hollyman", "ground": "#eaf4fb", "ink": "#1d2b42"}, {"url": "/about/", "name": "About", "title": "About Megan Hollyman, journalist", "ground": "#ffffff", "ink": "#1f2d75"}],$=s=>document.querySelector(s),stage=$('.cube'),strip=$('.strip'),PRE=false;
let at=+$('.face').dataset.page,busy=false;const got={};
const calm=matchMedia('(prefers-reduced-motion:reduce)');
// fetch another page's content; its own address still works without any of this
const get=i=>got[i]||=PRE?Promise.resolve(document.getElementById('t'+i).content.firstElementChild):fetch(P[i].url).then(r=>{if(!r.ok)throw 0;return r.text()}).then(t=>new DOMParser().parseFromString(t,'text/html').querySelector('.face')).catch(e=>{delete got[i];throw e});
const dress=()=>{const p=P[at];document.body.style.background=strip.style.background=p.ground;strip.style.color=p.ink;
  if(!PRE)document.title=p.title;$('meta[name=theme-color]')?.setAttribute('content',p.ground);
  strip.querySelectorAll('i').forEach((d,i)=>d.classList.toggle('on',i===at));
  const [a,b]=strip.querySelectorAll('a'),l=(at+3)%4,r=(at+1)%4;
  a.href=P[l].url;a.dataset.go=l;a.setAttribute('aria-label','Previous page: '+P[l].name);b.href=P[r].url;b.dataset.go=r;b.setAttribute('aria-label','Next page: '+P[r].name)};
const mark=()=>{if(!PRE)history.replaceState({i:at,y:scrollY},'')};
const turn=async(to,dir,o={})=>{
  if(busy||to===at)return;busy=true;let next;
  try{next=document.importNode(await get(to),true)}catch{location.href=P[to].url;return}
  if(!o.pop)mark();
  const old=$('.face'),y=scrollY,kept=old.contains(document.activeElement)||o.pop;
  if(!PRE&&!o.pop)history.pushState({i:to,y:0},'',P[to].url);
  at=to;const root=document.documentElement,still=calm.matches;
  if(!still){root.classList.add('turning');old.classList.add('out-'+dir);next.classList.add('in-'+dir)}
  stage.append(next);if(!still){old.scrollTop=y;next.scrollTop=o.y||0}
  dress();$('#say').textContent=P[at].name;
  if(!still)await new Promise(r=>setTimeout(r,910));
  old.remove();next.classList.remove('in-'+dir);root.classList.remove('turning');next.scrollTop=0;scrollTo({top:o.y||0,behavior:'instant'});
  if(kept)next.focus({preventScroll:true});busy=false;ahead();
};
const way=to=>(to-at+4)%4===3?'prev':'next';
const ahead=()=>[1,3].forEach(d=>get((at+d)%4).catch(()=>{}));
addEventListener('click',e=>{
  const s=e.target.closest('[data-slide]');
  if(s){const r=s.closest('section').querySelector('[data-row]');r.scrollBy({left:s.dataset.slide*r.clientWidth*.9,behavior:calm.matches?'auto':'smooth'});return}
  const v=e.target.closest('[data-video]');if(v&&!PRE&&!e.metaKey&&!e.ctrlKey&&!e.shiftKey&&!e.button){e.preventDefault();const f=document.createElement('iframe');f.src=v.dataset.video;f.title=v.dataset.title;f.allow='autoplay; fullscreen; picture-in-picture; encrypted-media';f.referrerPolicy='strict-origin-when-cross-origin';v.replaceWith(f);f.focus();return}
  const a=e.target.closest('[data-go]');if(!a||e.metaKey||e.ctrlKey||e.shiftKey||e.altKey||e.button)return;
  e.preventDefault();const to=+a.dataset.go;
  if(to===at)scrollTo({top:0,behavior:calm.matches?'auto':'smooth'});else turn(to,way(to));
});
addEventListener('keydown',e=>{
  if(e.metaKey||e.ctrlKey||e.shiftKey||e.altKey||e.target.closest?.('[data-row],input,textarea'))return;
  if(e.key==='ArrowRight')turn((at+1)%4,'next');if(e.key==='ArrowLeft')turn((at+3)%4,'prev');
});
if(!PRE){
  history.scrollRestoration='manual';
  if(history.state?.y)scrollTo(0,history.state.y);
  addEventListener('pagehide',mark);let t;addEventListener('scroll',()=>{clearTimeout(t);t=setTimeout(()=>{if(!busy)mark()},150)},{passive:true});
  addEventListener('popstate',e=>{const i=e.state?.i??P.findIndex(p=>p.url===location.pathname);if(i<0)return;const go=()=>busy?setTimeout(go,100):turn(i,way(i),{pop:true,y:e.state?.y});go()});
}
dress();(self.requestIdleCallback||setTimeout)(ahead);
})();