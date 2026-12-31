(()=>{
const P=[{"url": "/", "name": "Culture", "title": "Megan Hollyman: culture writing", "ground": "#3a0b20", "ink": "#fff0ea"}, {"url": "/ai-and-work/", "name": "AI & work", "title": "AI & work | Megan Hollyman", "ground": "#fff4ed", "ink": "#3b1c16"}, {"url": "/b2b-and-commercial/", "name": "b2b & commercial", "title": "b2b & commercial | Megan Hollyman", "ground": "#eaf4fb", "ink": "#1d2b42"}, {"url": "/about/", "name": "About", "title": "About Megan Hollyman, journalist", "ground": "#ffffff", "ink": "#1f2d75"}],$=s=>document.querySelector(s),stage=$('.cube'),strip=$('.strip'),menu=$('#menu'),up=$('.up'),PRE=false;
let at=+$('.face').dataset.page,busy=false,want=null;const small=matchMedia('(max-width:699px)');const got={};
const calm=matchMedia('(prefers-reduced-motion:reduce)');
// fetch another page's content; its own address still works without any of this
const get=i=>got[i]||=PRE?Promise.resolve(document.getElementById('t'+i).content.firstElementChild):fetch(P[i].url).then(r=>{if(!r.ok)throw 0;return r.text()}).then(t=>new DOMParser().parseFromString(t,'text/html').querySelector('.face')).catch(e=>{delete got[i];throw e});
const dress=()=>{const p=P[at];document.body.style.background=strip.style.background=p.ground;strip.style.color=p.ink;
  if(!PRE)document.title=p.title;$('meta[name=theme-color]')?.setAttribute('content',p.ground);
  strip.querySelectorAll('i').forEach((d,i)=>d.classList.toggle('on',i===at));
  menu.style.background=p.ground;menu.style.color=p.ink;up.dataset.k=at;
  menu.querySelectorAll('a').forEach((m,i)=>i===at?m.setAttribute('aria-current','page'):m.removeAttribute('aria-current'));
  const [a,b]=strip.querySelectorAll('a'),l=(at+3)%4,r=(at+1)%4;
  a.href=P[l].url;a.dataset.go=l;a.setAttribute('aria-label','Previous page: '+P[l].name);b.href=P[r].url;b.dataset.go=r;b.setAttribute('aria-label','Next page: '+P[r].name)};
const mark=()=>{if(!PRE)history.replaceState({i:at,y:scrollY},'')};
const turn=async(to,dir,o={})=>{
  if(busy){want=to;return}if(to===at)return;busy=true;want=null;up.classList.remove('show');let next;
  try{next=document.importNode(await get(to),true)}catch{location.href=P[to].url;return}
  if(!o.pop)mark();
  const old=$('.face'),y=scrollY,kept=old.contains(document.activeElement)||o.pop;
  if(!PRE&&!o.pop)history.pushState({i:to,y:0},'',P[to].url);
  at=to;const root=document.documentElement,still=calm.matches;
  if(!still){root.classList.add('turning');old.classList.add('out-'+dir);next.classList.add('in-'+dir)}
  stage.append(next);if(!still){old.scrollTop=y;next.scrollTop=o.y||0}
  dress();$('#say').textContent=P[at].name;
  if(!still)await new Promise(r=>setTimeout(r,small.matches?430:910));
  old.remove();next.classList.remove('in-'+dir);root.classList.remove('turning');next.scrollTop=0;scrollTo({top:o.y||0,behavior:'instant'});
  if(kept)next.focus({preventScroll:true});busy=false;ahead();if(want!==null&&want!==at)turn(want,way(want));want=null;
};
const way=to=>(to-at+4)%4===3?'prev':'next';
const ahead=()=>[1,3,2].forEach(d=>get((at+d)%4).catch(()=>{}));
addEventListener('click',e=>{
  const s=e.target.closest('[data-slide]');
  if(s){const r=s.closest('section').querySelector('[data-row]');r.scrollBy({left:s.dataset.slide*r.clientWidth*.9,behavior:calm.matches?'auto':'smooth'});return}
  const v=e.target.closest('[data-video]');if(v&&!PRE&&!e.metaKey&&!e.ctrlKey&&!e.shiftKey&&!e.button){e.preventDefault();const f=document.createElement('iframe');f.src=v.dataset.video;f.title=v.dataset.title;f.allow='autoplay; fullscreen; picture-in-picture; encrypted-media';f.referrerPolicy='strict-origin-when-cross-origin';v.replaceWith(f);f.focus();return}
  if(e.target.closest('.burger')){menu.showModal();return}
  if(e.target===menu||e.target.closest('.shut')){menu.close();return}
  if(e.target.closest('.up')){up.classList.remove('show');scrollTo({top:0,behavior:calm.matches?'auto':'smooth'});return}
  const a=e.target.closest('[data-go]');if(!a||e.metaKey||e.ctrlKey||e.shiftKey||e.altKey||e.button)return;
  e.preventDefault();if(menu.open)menu.close();const to=+a.dataset.go;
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
// phones: back to top shows only once the page has come to rest
{let t;addEventListener('scroll',()=>{up.classList.remove('show');clearTimeout(t);t=setTimeout(()=>{if(!busy&&scrollY>innerHeight*.8)up.classList.add('show')},300)},{passive:true})}
// phones: swipe to turn; the margin on that side is drawn out under the finger, naming the page it leads to
{const REST=12,FULL=112,ARM=50;let g=null;
const end=()=>{const q=g;g=null;if(!q?.tab)return;const t=q.tab;t.style.transition='transform .28s ease';q.pull(0);setTimeout(()=>t.remove(),300)};
addEventListener('touchstart',e=>{
  if(g){end();return}
  const p=e.touches[0];
  if(!small.matches||menu.open||e.touches.length>1||(visualViewport?.scale||1)>1.05||p.clientX<20||p.clientX>innerWidth-8||e.target.closest?.('[data-row],iframe,input'))return;
  g={x:p.clientX,y:p.clientY,t:e.timeStamp,d:0,mid:busy};
},{passive:true});
addEventListener('touchmove',e=>{
  if(!g)return;const p=e.touches[0],dx=p.clientX-g.x,dy=p.clientY-g.y;
  if(g.mid){g.dx=dx;return}
  if(!g.tab){
    if(Math.hypot(dx,dy)<10)return;
    if(Math.abs(dx)<Math.abs(dy)*1.1){g=null;return}
    const dir=dx<0?'next':'prev',face=$('.face'),edge=face.querySelectorAll('.edge')[dir==='next'?1:0],tab=document.createElement('div');
    tab.className='tab '+dir;tab.setAttribute('aria-hidden','true');tab.style.top=Math.max(0,face.querySelector('header').getBoundingClientRect().bottom)+'px';
    const c=edge.cloneNode(true);c.className='';c.removeAttribute('href');tab.append(c);document.body.append(tab);
    const s=dir==='next'?1:-1;
    Object.assign(g,{dir,tab,sign:-s,pull:d=>{tab.style.transform=`translateX(${s*(FULL-REST-Math.min(FULL-REST,d*.9))}px)`;tab.classList.toggle('ready',d>=ARM)}});
  }
  g.d=Math.max(0,dx*g.sign);g.pull(g.d);
},{passive:true});
addEventListener('touchend',e=>{
  if(!g)return;
  if(g.mid){const x=g.dx||0;g=null;if(Math.abs(x)>=ARM)turn((at+(x<0?1:3))%4,x<0?'next':'prev');return} // a swipe made mid-turn follows on
  const {tab,dir,d,t}=g,go=tab&&(d>=ARM||d>18&&d/(e.timeStamp-t)>.3);end();
  if(go)turn((at+(dir==='next'?1:3))%4,dir);
},{passive:true});
addEventListener('touchcancel',end,{passive:true});}
dress();(self.requestIdleCallback||setTimeout)(ahead);
})();