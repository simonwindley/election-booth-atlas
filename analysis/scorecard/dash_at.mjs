import { createRequire } from 'module'; import fs from 'fs'; const { chromium } = createRequire(import.meta.url)('playwright');
const [out, code, feed] = process.argv.slice(2);
const data = JSON.parse(fs.readFileSync('/tmp/claude-0/sp/replay/site_wt/site/data/live/latest.json'));
const b = await chromium.launch(); const p = await b.newPage();
await p.route(/fonts.googleapis|fonts.gstatic|goatcounter|zgo.at|openfreemap|bsky|cdnjs/, r => r.abort());
await p.route('**/maplibre-gl.js', r => r.fulfill({ path: '/tmp/claude-0/sp/ml/package/dist/maplibre-gl.js', contentType: 'application/javascript' }));
await p.goto('http://localhost:8791/index.html?debug#dash'); await p.waitForTimeout(12000);
const o = await p.evaluate(async (d) => { const A = window.__atlas; if (!A || !A.dashRows) return { error: 'no __atlas.dashRows', keys: A ? Object.keys(A) : null };
  if (A.loadLive) A.loadLive(d); const E = 'vic2026';
  for (let i = 0; i < 40; i++) { const n = A.dashRows(E).filter(r => r.proj && r.proj.tcp).length; if (n >= Object.keys(d.contests).length) break; await new Promise(r => setTimeout(r, 500)); }
  const o = {}; for (const r of A.dashRows(E)) { const P = r.proj; if (!P || !P.tcp) continue;
    o[r.cid] = { status: r.status, pair: P.tcp.pair.map(x => [x.party, +(100 * x.share).toFixed(2)]), counted: r.counted ?? null, countedShare: r.countedShare ?? null }; }
  return { fetched: d.fetched_at, seats: o }; }, data);
o.code = code; o.feed = feed; fs.writeFileSync(out, JSON.stringify(o)); console.log('seats', o.seats ? Object.keys(o.seats).length : o.error); await b.close();
