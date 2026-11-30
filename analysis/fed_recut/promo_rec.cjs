const { chromium } = require('playwright'); const fs=require('fs'); const {setup}=require('./ex2.cjs');
const OUT='/tmp/claude-0/sp/promo/raw'; fs.rmSync(OUT,{recursive:true,force:true}); fs.mkdirSync(OUT,{recursive:true});
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
(async()=>{const b=await chromium.launch();const ctx=await b.newContext({viewport:{width:540,height:675},deviceScaleFactor:2,isMobile:true,hasTouch:true});
await ctx.addInitScript(()=>{window.__sc=()=>{const v=document.querySelector('.view.active');const pg=v&&v.querySelector('.page');return (pg&&pg.scrollHeight>pg.clientHeight+4)?pg:v;};});
await ctx.addInitScript(()=>{try{if(!sessionStorage.getItem('seeded')){localStorage.setItem('atlas.watch',JSON.stringify(['vic-benambra','vic-albert-park','vic-williamstown']));sessionStorage.setItem('seeded','1');}}catch(e){}});
const p=await ctx.newPage();await setup(p);const errs=[];p.on('pageerror',e=>errs.push(e.message));
const cdp=await ctx.newCDPSession(p);const frames=[];let rec=false;const T0=Date.now();const marks={};const mark=n=>{marks[n]=(Date.now()-T0)/1000;console.log('mark',n,marks[n]);};
cdp.on('Page.screencastFrame',async f=>{try{await cdp.send('Page.screencastFrameAck',{sessionId:f.sessionId});}catch(e){} if(!rec)return;const t=(Date.now()-T0)/1000;const fn=`${OUT}/f${String(frames.length).padStart(5,'0')}.jpg`;fs.writeFileSync(fn,Buffer.from(f.data,'base64'));frames.push({fn,t});});
await cdp.send('Page.startScreencast',{format:'jpeg',quality:92,maxWidth:1080,maxHeight:1350,everyNthFrame:1});
const view=()=>p.evaluate(()=>window.__sc());
const smooth=async(target,ms)=>{await p.evaluate(async([target,ms])=>{const v=window.__sc();const s=v.scrollTop,d=target-s,t0=performance.now();await new Promise(res=>{const step=()=>{const k=Math.min(1,(performance.now()-t0)/ms);const e=k<.5?2*k*k:1-Math.pow(-2*k+2,2)/2;v.scrollTop=s+d*e;k<1?requestAnimationFrame(step):res();};requestAnimationFrame(step);});},[target,ms]);};
const yOf=sel=>p.evaluate(sel=>{const v=window.__sc();const e=typeof sel==='string'?document.querySelector(sel):null;return e?e.getBoundingClientRect().top+v.scrollTop:null;},sel);
const yText=(tag,txt)=>p.evaluate(([tag,txt])=>{const v=window.__sc();const e=[...document.querySelectorAll('.view.active '+tag)].find(e=>e.textContent.includes(txt));return e?e.getBoundingClientRect().top+v.scrollTop:null;},[tag,txt]);
// ---- MAP
await p.goto('http://127.0.0.1:8765/index.html#map');await sleep(16000);
await p.addStyleTag({content:'#legend{display:none!important}'});
await p.click('#btn-mapfull');await sleep(1000);
await p.evaluate(()=>{const m=window.__map;m.resize();m.jumpTo({center:[145.0,-37.15],zoom:5.55});});await sleep(3000);
rec=true;mark('map0');await sleep(2600);
mark('fly');await p.evaluate(()=>window.__map.flyTo({center:[145.29,-38.03],zoom:11.5,duration:3800,essential:true}));await sleep(4300);
const booth=async(id)=>{await p.evaluate(async(id)=>{const m=window.__map;const src=m.queryRenderedFeatures({layers:['booth-dots']}).find(f=>f.properties.booth_id===id)||m.querySourceFeatures? null:null;},id);
 const ll=await p.evaluate((id)=>{const m=window.__map;const f=m.queryRenderedFeatures({layers:['booth-dots']}).find(f=>f.properties.booth_id===id);return f?f.geometry.coordinates:null;},id);
 if(!ll){console.log('missing',id);return;}
 await p.evaluate((ll)=>{const m=window.__map;const H=m.getContainer().clientHeight,W=m.getContainer().clientWidth;m.easeTo({center:ll,offset:[200-W/2,190-H/2],duration:1100});},ll);await sleep(1250);
 const r=await p.evaluate((ll)=>{const m=window.__map;const q=m.project(ll);const R=m.getContainer().getBoundingClientRect();return {x:R.left+q.x,y:R.top+q.y};},ll);
 await p.mouse.move(r.x-40,r.y+30);await p.mouse.move(r.x,r.y,{steps:8});await sleep(150);await p.mouse.click(r.x,r.y);mark('b_'+id);await sleep(2300);};
mark('booths');
for(const id of ['vic-narre-warren-south-river-gum','vic-narre-warren-south-hillsmeade','vic-narre-warren-south-courtenay-gardens'])await booth(id);
// ---- electorate
mark('elec');await p.mouse.move(530,40);
await p.evaluate(()=>{const b=[...document.querySelectorAll('#seg-unit button')].find(b=>b.dataset.v==='contest');b.click();});await sleep(700);
await p.evaluate(()=>window.__map.easeTo({center:[145.27,-38.06],zoom:10.4,duration:1500}));await sleep(1900);
{const r=await p.evaluate(()=>{const m=window.__map;const q=m.project([145.255,-38.035]);const R=m.getContainer().getBoundingClientRect();return {x:R.left+q.x,y:R.top+q.y};});
 await p.mouse.move(r.x-60,r.y-40);await p.mouse.move(r.x,r.y,{steps:10});await sleep(200);await p.mouse.click(r.x,r.y);mark('seatclick');await sleep(3200);}
// go to seat page via the detail button
mark('toSeat');
const ok=await p.evaluate(()=>{const b=[...document.querySelectorAll('#detail button, #detail a')].find(b=>/Go to the Narre Warren South page/.test(b.textContent));if(b){b.click();return true;}return false;});
if(!ok){console.log('no seat btn');await p.evaluate(()=>location.hash='#seat/vic-narre-warren-south');}
await sleep(3500);mark('seat0');await sleep(1200);
{const bb=await p.$('#view-seat .watch-btn.big');const bx=await bb.boundingBox();await p.mouse.move(bx.x+bx.width/2-30,bx.y+40);await p.mouse.move(bx.x+bx.width/2,bx.y+bx.height/2,{steps:8});await sleep(200);await bb.click();mark('watch');await sleep(1800);}
{const y=await yText('h3','First preferences');await smooth(y-190,1800);await sleep(1400);const y2=await yText('h3','Projected two-candidate');mark('proj');await smooth(y2-200,1400);await sleep(2200);}
// ---- dashboard
mark('toDash');await p.evaluate(()=>{const a=[...document.querySelectorAll('nav a, nav button, header a')].find(a=>a.textContent.trim()==='Dashboard');a.click();});
await sleep(9000);
await p.evaluate(()=>{const s=document.getElementById('dash-status');s.value='watching';s.dispatchEvent(new Event('change'));});await sleep(1200);
{const y=await yOf('#dash-status');await p.evaluate(y=>window.__sc().scrollTo(0,y-260),y);}await sleep(1500);
mark('dash0');await sleep(800);
{const y=await yOf('#dash-table');await smooth(y-170,1500);}await sleep(1800);
mark('replay');
{const btn=await p.evaluateHandle(()=>[...document.querySelectorAll('#dash-table tr.clickable')].find(r=>r.textContent.includes('Narre')).querySelector('.replay-btn'));const bx=await btn.boundingBox();await p.mouse.move(bx.x+bx.width/2-40,bx.y+bx.height/2+40);await p.mouse.move(bx.x+bx.width/2,bx.y+bx.height/2,{steps:8});await sleep(200);await btn.click();}
await sleep(500);
{const y=await p.evaluate(()=>{const v=window.__sc();const e=[...document.querySelectorAll('.view.active *')].find(e=>e.children.length<3&&/COUNT BY COUNT|Count by count/.test(e.textContent)&&e.getBoundingClientRect().height<40&&e.getBoundingClientRect().height>0&&e.closest('#dash-table'));return e?e.getBoundingClientRect().top+v.scrollTop:null;});console.log('cbc y',y);if(y)await smooth(y-250,1300);}
await sleep(15500);mark('end');rec=false;
await cdp.send('Page.stopScreencast');fs.writeFileSync(OUT+'/frames.json',JSON.stringify({frames,marks}));console.log('frames',frames.length,'errs',errs.slice(0,3));await b.close();})();
