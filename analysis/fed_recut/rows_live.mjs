import { createRequire } from 'module'; import fs from 'fs';
const { chromium } = createRequire(import.meta.url)('playwright');
const d = JSON.parse(fs.readFileSync('latest_0953.json'));
const b = await chromium.launch(); const p = await b.newPage();
await p.goto('http://localhost:8765/index.html?debug#dash', { waitUntil: 'networkidle' }); await p.waitForTimeout(9000);
const r = await p.evaluate(async (d) => { const A = window.__atlas; A.loadLive(d); await new Promise(r => setTimeout(r, 3000)); const out=[];
 for (const cid of Object.keys(d.contests)) { try { const P = A.projectSeat(cid); const C = Object.fromEntries(d.contests[cid].candidates.map(c => [c.candidate_id, c]));
  out.push({cid, seat:d.contests[cid].name, status: typeof P.status==='object'?JSON.stringify(P.status):P.status, pair: P.tcp.pair.map(x=>[C[x.cand.candidate_id].surname, C[x.cand.candidate_id].party, +(100*x.share).toFixed(1), Math.round(x.votes)]), counted:P.counted, expected:P.expected}); } catch(e) { out.push({cid, err:e.message}); } }
 return out; }, d);
fs.writeFileSync('rows_live_0953.json', JSON.stringify(r)); 
const g=p=>p==='LIB'||p==='NAT'?'COAL':p; const c={}; for (const x of r) { if(!x.pair) continue; const w=g(x.pair[0][1]); c[w]=(c[w]||0)+1; } console.log(JSON.stringify(c));
for (const x of r.filter(x=>['vic-prahran','vic-melbourne','vic-narre-warren-south','vic-williamstown','vic-benambra'].includes(x.cid))) console.log(x.cid, x.status, JSON.stringify(x.pair), x.counted, Math.round(x.expected));
console.log('statuses', [...new Set(r.map(x=>x.status))].slice(0,8));
await b.close();
