const { chromium } = require('playwright'); const fs = require('fs'); const V = '/tmp/claude-0/sp/vid/vendor';
async function setup(p){
  await p.route(/maplibre-gl\.js/, r => r.fulfill({ body: fs.readFileSync(V + '/maplibre-gl-4.7.1/package/dist/maplibre-gl.js', 'utf8') + ';(()=>{const M=maplibregl.Map;maplibregl.Map=class extends M{constructor(o){o.preserveDrawingBuffer=true;super(o);window.__map=this}}})();', contentType: 'text/javascript' }));
  await p.route(/maplibre-gl\.css/, r => r.fulfill({ body: fs.readFileSync(V + '/maplibre-gl-4.7.1/package/dist/maplibre-gl.css'), contentType: 'text/css' }));
  await p.route(/alasql/, r => r.fulfill({ body: fs.readFileSync(V + '/alasql-4.3.3/package/dist/alasql.min.js'), contentType: 'text/javascript' }));
  await p.route(/fonts.googleapis|fonts.gstatic|goatcounter|zgo.at/, r => r.abort());
}
module.exports={setup};
if (require.main===module) (async()=>{const b=await chromium.launch();const [w,h]=process.argv[2].split('x').map(Number);
 const ctx=await b.newContext({viewport:{width:w,height:h},deviceScaleFactor:1,isMobile:process.argv[4]==='m',hasTouch:process.argv[4]==='m'});const p=await ctx.newPage();const errs=[];p.on('pageerror',e=>errs.push(e.message));await setup(p);
 for(const hash of process.argv[3].split(',')){await p.goto('http://127.0.0.1:8765/index.html#'+hash);await p.waitForTimeout(14000);await p.screenshot({path:'shots/'+hash.replace(/\W/g,'_')+'_'+w+'.png'});}
 console.log(errs.slice(0,3));await b.close();})();
