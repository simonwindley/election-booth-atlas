import { createRequire } from 'module'; import fs from 'fs';
const { chromium } = createRequire(import.meta.url)('playwright');
const b = await chromium.launch(); const p = await b.newPage(); const errs = []; p.on('pageerror', e => errs.push(e.message));
await p.goto('http://localhost:8765/index_fed.html?debug#dash', { waitUntil: 'networkidle' }); await p.waitForTimeout(14000);
const data = JSON.parse(fs.readFileSync('/mnt/user-data/uploads/Election Analyser/site/data/live/latest.json'));
const fed = JSON.parse(fs.readFileSync('fed/fed_fp.json'));
const r = await p.evaluate(async ([d, fed]) => { window.__atlas.loadLive(d); const F = window.__fed; await F.ensurePref(); const W = F.prefWeights(F.LIVE.election || 'vic2026').W;
  const out = {};
  for (const [id, v] of Object.entries(fed.divisions)) {
    const fps = Object.entries(v.fp).filter(([k, n]) => n > 0).map(([k, n]) => ({ id: k, party: k === 'COAL' ? 'LIB' : k, votes: n, cand: {} }));
    const { final } = F.simulateCount(fps, W, null, {}); const tot = [...final.values()].reduce((a, b) => a + b, 0);
    out[id] = { name: v.name, tcp: [...final].map(([k, n]) => [k, +(100 * n / tot).toFixed(1)]).sort((a, b) => b[1] - a[1]) };
  }
  return out; }, [data, fed]);
fs.writeFileSync('fed/fed_tcp.json', JSON.stringify(r, null, 1)); console.log('errors', errs.slice(0, 3));
for (const [k, v] of Object.entries(r).sort((a, b) => a[1].name.localeCompare(b[1].name))) console.log(v.name.padEnd(14), v.tcp.map(x => x.join(' ')).join(' v '));
await b.close();
