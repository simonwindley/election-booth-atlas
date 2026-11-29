// final two for a re-cut file with a chosen flow set: node fed/histtcp.mjs <fp json> <flows eid> <out json>
import { createRequire } from 'module'; import fs from 'fs';
const { chromium } = createRequire(import.meta.url)('playwright');
const [inp, eidFlows, outp] = process.argv.slice(2);
const b = await chromium.launch(); const p = await b.newPage();
await p.goto('http://localhost:8765/index_fed.html?debug#dash', { waitUntil: 'networkidle' }); await p.waitForTimeout(14000);
const fed = JSON.parse(fs.readFileSync(inp));
const r = await p.evaluate(async ([fed, eidFlows]) => { const F = window.__fed; await F.ensurePref(); const W = F.prefWeights(eidFlows).W; const out = {};
  for (const [id, v] of Object.entries(fed.divisions)) { const fps = Object.entries(v.fp).filter(([k, n]) => n > 0).map(([k, n]) => ({ id: k, party: k === 'COAL' ? 'LIB' : k, votes: n, cand: {} }));
    const { final } = F.simulateCount(fps, W, null, {}); const tot = [...final.values()].reduce((a, b) => a + b, 0);
    out[id] = { name: v.name, tcp: [...final].map(([k, n]) => [k, +(100 * n / tot).toFixed(1)]).sort((a, b) => b[1] - a[1]) }; }
  return out; }, [fed, eidFlows]);
fs.writeFileSync(outp, JSON.stringify(r)); await b.close(); console.log('ok', Object.keys(r).length);
