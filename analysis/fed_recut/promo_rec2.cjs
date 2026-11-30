const { chromium } = require('playwright'); const fs=require('fs'); const {setup}=require('./ex2.cjs');
const OUT='/tmp/claude-0/sp/promo/raw2'; fs.rmSync(OUT,{recursive:true,force:true}); fs.mkdirSync(OUT,{recursive:true});
const FR=1000/30; const man=[]; const marks={}; let nf=0, fileN=0, lastFile=null;
(async()=>{const b=await chromium.launch();const ctx=await b.newContext({viewport:{width:540,height:675},deviceScaleFactor:2,isMobile:true,hasTouch:true});
await ctx.addInitScript(()=>{window.__sc=()=>{const v=document.querySelector('.view.active');const pg=v&&v.querySelector('.page');return (pg&&pg.scrollHeight>pg.clientHeight+4)?pg:v;};});
await ctx.addInitScript(()=>{try{if(!sessionStorage.getItem('seeded')){localStorage.setItem('atlas.watch',JSON.stringify(['vic-benambra','vic-albert-park','vic-williamstown']));sessionStorage.setItem('seeded','1');}}catch(e){}});
const p=await ctx.newPage();await setup(p);const errs=[];p.on('pageerror',e=>errs.push(e.message));
await p.clock.install();
const mark=n=>{marks[n]=nf;console.log('mark',n,nf);};
const snap=async()=>{const fn=`${OUT}/s${String(fileN++).padStart(5,'0')}.jpg`;await p.screenshot({path:fn,quality:92,timeout:15000});lastFile=fn;return fn;};
const shot=async(n,step=FR)=>{for(let i=0;i<n;i++){await p.clock.runFor(step);const fn=await snap();man.push({f:fn});nf++;}};
const hold=async(n)=>{await p.clock.runFor(FR);const fn=await snap();man.push({f:fn,n});nf+=n;await p.clock.runFor(FR*(n-1));};
const pause=async()=>{const now=await p.evaluate(()=>Date.now());await p.clock.pauseAt(now+50);};
const live=async(ms)=>{await p.clock.resume();await p.waitForTimeout(ms);await pause();};
const xfadeTo=async(n)=>{const a=lastFile;await p.clock.runFor(FR);const bfn=await snap();man.push({xa:a,xb:bfn,n});nf+=n;};
const ease=k=>k<.5?2*k*k:1-Math.pow(-2*k+2,2)/2;
const ripple=async(x,y,click,n=16,clickAt=4)=>{await p.evaluate(([x,y])=>{let r=document.getElementById('__rip');if(!r){r=document.createElement('div');r.id='__rip';document.body.appendChild(r);}
 Object.assign(r.style,{position:'fixed',left:(x-26)+'px',top:(y-26)+'px',width:'52px',height:'52px',borderRadius:'50%',border:'3px solid rgba(255,255,255,.95)',background:'rgba(43,117,116,.35)',boxShadow:'0 0 0 2px rgba(27,43,75,.35)',zIndex:99999,pointerEvents:'none',opacity:0});},[x,y]);
 for(let k=0;k<n;k++){const u=k/(n-1);await p.evaluate(([s,o])=>{const r=document.getElementById('__rip');r.style.transform=`scale(${s})`;r.style.opacity=o;},[k<clickAt?0.6+0.4*k/clickAt:1+0.5*(k-clickAt)/(n-clickAt), k<clickAt?Math.min(1,k/2):Math.max(0,1-(k-clickAt)/(n-clickAt))]);
  if(k===clickAt&&k===n-1){await click();break;} if(k===clickAt) await click(); await shot(1);}
 await p.evaluate(()=>{const r=document.getElementById('__rip');if(r)r.style.opacity=0;});};
const scrollTo=async(target,n)=>{const s=await p.evaluate(()=>window.__sc().scrollTop);for(let i=1;i<=n;i++){await p.evaluate(y=>{window.__sc().scrollTop=y;},s+(target-s)*ease(i/n));await shot(1);}};
const yText=(tag,txt)=>p.evaluate(([tag,txt])=>{const v=window.__sc();const e=[...document.querySelectorAll('.view.active '+tag)].find(e=>e.textContent.includes(txt));return e?e.getBoundingClientRect().top+v.scrollTop:null;},[tag,txt]);
const yOf=sel=>p.evaluate(sel=>{const v=window.__sc();const e=document.querySelector(sel);return e?e.getBoundingClientRect().top+v.scrollTop:null;},sel);
const mapPt=ll=>p.evaluate((ll)=>{const m=window.__map;const q=m.project(ll);const R=m.getContainer().getBoundingClientRect();return {x:R.left+q.x,y:R.top+q.y};},ll);
// ---------- MAP
await p.goto('http://127.0.0.1:8765/index.html#map');await p.waitForTimeout(16000);
await p.addStyleTag({content:'#legend{display:none!important}'});
await p.click('#btn-mapfull');await p.waitForTimeout(800);
await p.evaluate(()=>{const m=window.__map;m.resize();m.jumpTo({center:[145.0,-37.15],zoom:5.55});});await p.waitForTimeout(2500);
await p.mouse.move(270,660);
await pause();
mark('open');await hold(80);
mark('fly');await p.evaluate(()=>window.__map.flyTo({center:[145.29,-38.03],zoom:11.5,duration:3800,essential:true,curve:1.3}));await shot(118);
const booth=async(id,first)=>{const ll=await p.evaluate((id)=>{const m=window.__map;const f=m.queryRenderedFeatures({layers:['booth-dots']}).find(f=>f.properties.booth_id===id);return f?f.geometry.coordinates:null;},id);
 if(!ll){console.log('missing',id);return;}
 await p.mouse.move(270,660); // off the map: tooltip hides
 await p.evaluate((ll)=>{const m=window.__map;const H=m.getContainer().clientHeight,W=m.getContainer().clientWidth;m.easeTo({center:ll,offset:[190-W/2,195-H/2],duration:1000});},ll);await shot(first?34:32);
 const r=await mapPt(ll);
 mark('b_'+id);await ripple(r.x,r.y,async()=>{await p.mouse.move(r.x,r.y);await p.mouse.click(r.x,r.y);});await shot(46);};
mark('booths');
let first=true;for(const id of ['vic-narre-warren-south-river-gum','vic-narre-warren-south-hillsmeade','vic-narre-warren-south-courtenay-gardens']){await booth(id,first);first=false;}
// ---------- electorate
await p.mouse.move(270,660);
mark('zoomout');await p.evaluate(()=>window.__map.easeTo({center:[145.27,-38.055],zoom:10.45,duration:1300}));await shot(42);
await p.evaluate(()=>{const b=[...document.querySelectorAll('#seg-unit button')].find(b=>b.dataset.v==='contest');b.click();});
await p.clock.runFor(600);mark('elec');await xfadeTo(14);await shot(14);
{const r=await mapPt([145.255,-38.035]);await ripple(r.x,r.y,async()=>{await p.mouse.move(r.x,r.y);await p.mouse.click(r.x,r.y);});mark('seatclick');await shot(70);}
// ---------- to seat page
{const bb=await p.evaluateHandle(()=>[...document.querySelectorAll('#detail button, #detail a')].find(b=>/Go to the Narre Warren South page/.test(b.textContent)));const bx=await bb.boundingBox();
 await ripple(bx.x+bx.width*0.4,bx.y+bx.height/2,async()=>{await bb.click();},11,10);}
await live(3500);await p.evaluate(()=>window.__sc().scrollTop=0);await p.clock.runFor(200);
mark('seat');await xfadeTo(12);await hold(18);
{const bb=await p.$('#view-seat .watch-btn.big');const bx=await bb.boundingBox();await ripple(bx.x+bx.width/2,bx.y+bx.height/2,async()=>{await bb.click();});mark('watch');await shot(36);}
{const y=await yText('h3','First preferences');await scrollTo(y-190,48);await hold(36);const y2=await yText('h3','Projected two-candidate');mark('proj');await scrollTo(y2-205,40);await hold(54);}
// ---------- dashboard
{const a=await p.evaluateHandle(()=>[...document.querySelectorAll('nav a, nav button, header a')].find(a=>a.textContent.trim()==='Dashboard'));const bx=await a.boundingBox();
 // header is at the top of the viewport
 await ripple(bx.x+bx.width/2,bx.y+bx.height/2,async()=>{await a.click();},11,10);}
await live(9000);
await p.evaluate(()=>{const s=document.getElementById('dash-status');s.value='watching';s.dispatchEvent(new Event('change'));});await live(1500);
{const y=await yOf('#dash-status');await p.evaluate(y=>window.__sc().scrollTop=y-250,y);}await p.clock.runFor(300);
mark('dash');await xfadeTo(12);await hold(24);
{const y=await yOf('#dash-table');await scrollTo(y-160,44);}await hold(40);
{const btn=await p.evaluateHandle(()=>[...document.querySelectorAll('#dash-table tr.clickable')].find(r=>r.textContent.includes('Narre')).querySelector('.replay-btn'));const bx=await btn.boundingBox();
 mark('replay');await ripple(bx.x+bx.width/2,bx.y+bx.height/2,async()=>{await btn.click();});}
await shot(6);
{const y=await p.evaluate(()=>{const v=window.__sc();const e=[...document.querySelectorAll('#dash-table *')].find(e=>e.children.length<3&&/Count by count/i.test(e.textContent)&&e.getBoundingClientRect().height>0&&e.getBoundingClientRect().height<40);return e?e.getBoundingClientRect().top+v.scrollTop:null;});console.log('cbc',y);if(y)await scrollTo(y-250,36);}
// replay runs on the site's own timers: step 1.45x
for(let i=0;i<400;i++){await shot(1,FR*1.9);if(i>20&&i%3===0){const done=await p.evaluate(()=>/Count 6 of 6/.test(document.querySelector('#dash-table').textContent));if(done){console.log('replay done at',i);break;}}}
await shot(24,FR*1.9);
mark('replayEnd');await hold(60);
mark('end');
fs.writeFileSync(OUT+'/man.json',JSON.stringify({man,marks,nf}));console.log('frames',nf,'files',fileN,'errs',errs.slice(0,3));await b.close();})();
