// What a candidate calibration does to the projection: every seat's projected winner, share and status under the calibration in force
// and under the candidate, on the same feed. Used by tools/calib_loop.py before it adopts a refit, for its log.
//   node tools/calib/calib_impact.mjs <latest.json> <candidate.json> <out.json>      (site/ served on CALIB_PORT, default 8765, with index_fit.html built)
import { createRequire } from 'module'; import fs from 'fs';
const { chromium } = createRequire(import.meta.url)('playwright');
const [inFile, candFile, outFile] = process.argv.slice(2);
const PORT = process.env.CALIB_PORT || 8765;
const data = JSON.parse(fs.readFileSync(inFile)), cand = JSON.parse(fs.readFileSync(candFile));
const b = await chromium.launch(); const p = await b.newPage(); const errs = []; p.on('pageerror', e => errs.push(e.message));
await p.route('**/data/live/latest.json*', r => r.fulfill({ status: 200, contentType: 'application/json', body: JSON.stringify(data) }));
await p.goto(`http://localhost:${PORT}/index_fit.html?debug#dash`, { waitUntil: 'networkidle' }); await p.waitForTimeout(12000);
const res = await p.evaluate(async ([d, cal]) => {
  const A = window.__atlas, F = window.__fed; A.loadLive(d); await F.ensurePref(); await F.ensureHtv(F.LIVE.election); await F.ensureHtv(F.HTV_BASE);
  const snap = () => { const o = {}; for (const r of A.dashRows(F.LIVE.election)) { const P = r.proj; if (!P || !P.tcp) continue;
    o[r.cid] = { seat: r.name, status: r.status, pair: P.tcp.pair.map(x => [x.party, (x.cand && x.cand.surname) || '', +(100 * x.share).toFixed(2)]) }; } return o; };
  // the projection needs the booth census profiles too: wait until every seat has one
  for (let i = 0; i < 40 && Object.keys(snap()).length < Object.keys(d.contests).length; i++) await new Promise(r => setTimeout(r, 500));
  const before = snap(); F.applyCalibFile(cal); window.__calReset(); const after = snap();
  return { before, after }; }, [data, cand]);
const changes = [];
for (const [cid, a] of Object.entries(res.before)) { const z = res.after[cid]; if (!z) continue;
  const win = a.pair[0][0] !== z.pair[0][0], pair = a.pair.map(x => x[0]).sort().join() !== z.pair.map(x => x[0]).sort().join(), st = a.status !== z.status, mv = z.pair[0][2] - (z.pair[0][0] === a.pair[0][0] ? a.pair[0][2] : 100 - a.pair[0][2]);
  if (win || pair || st || Math.abs(mv) >= 1) changes.push({ cid, seat: a.seat, winnerChanges: win, pairChanges: pair, statusChanges: st, before: a, after: z }); }
const tally = (X) => { const t = {}; for (const v of Object.values(X)) { const k = ['LIB', 'NAT'].includes(v.pair[0][0]) ? 'COAL' : v.pair[0][0]; t[k] = (t[k] || 0) + 1; } return t; };
const out = { feed: data.fetched_at, seats: Object.keys(res.before).length, totals: { before: tally(res.before), after: tally(res.after) }, changes, errors: errs.slice(0, 3) };
fs.writeFileSync(outFile, JSON.stringify(out, null, 1)); await b.close();
console.log(`impact: ${out.seats} seats; ${changes.filter(c => c.winnerChanges).length} change hands, ${changes.filter(c => c.statusChanges).length} change status${errs.length ? '; page errors: ' + errs.slice(0, 2).join(' | ') : ''}`);
