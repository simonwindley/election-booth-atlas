const { chromium } = require('playwright'); const {setup:s0}=require('./peek.cjs');
async function setup(p){ await s0(p); await p.route(/openfreemap\.org\/styles/, r => r.fulfill({ body: JSON.stringify({ version: 8, sources: {}, layers: [{ id: 'bg', type: 'background', paint: { 'background-color': '#D7E6EE' } }] }), contentType: 'application/json' })); }
module.exports={setup};
if(require.main===module)(async()=>{const b=await chromium.launch();const ctx=await b.newContext({viewport:{width:540,height:675},deviceScaleFactor:1,isMobile:true,hasTouch:true});const p=await ctx.newPage();const errs=[];p.on('pageerror',e=>errs.push(e.message));await setup(p);
await p.goto('http://127.0.0.1:8765/index.html#map');await p.waitForTimeout(14000);
await p.screenshot({path:'shots/ex2a.png'});
await p.click('#btn-mapfull');await p.waitForTimeout(1500);
await p.evaluate(()=>window.__map.jumpTo({center:[145.30,-38.035],zoom:11.3}));await p.waitForTimeout(2500);
await p.screenshot({path:'shots/ex2b.png'});
const pts=await p.evaluate(()=>{const m=window.__map;return m.queryRenderedFeatures({layers:['booth-dots']}).filter(f=>f.properties.booth_id.startsWith('vic-narre-warren-south')).map(f=>({id:f.properties.booth_id,r:f.properties.r,c:f.properties.color,px:m.project(f.geometry.coordinates)}));});
console.log(pts.length, JSON.stringify(pts.slice(0,30)));
const big=pts.sort((a,b)=>b.r-a.r)[0];await p.tap('#map',{position:{x:big.px.x,y:big.px.y}}).catch(e=>console.log('tap',e.message));
await p.waitForTimeout(2000);await p.screenshot({path:'shots/ex2c.png'});
console.log(errs.slice(0,3));await b.close();})();
