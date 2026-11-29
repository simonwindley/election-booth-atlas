// Is a seat's preference miss local signal or noise? Split each seat's two-candidate-counted booths into halves; learn the seat's miss on one half,
// predict the other half's two-candidate split. Compares: no correction; additive correction (what the site's self-correction does); a seat "tilt"
// (flows into one finalist's party scaled by exp(theta), theta fitted on the first half) which, unlike the additive fix, can be carried into a
// count with a different final pair. Shrinkage w = n / (n + k) for several k.
import { createRequire } from 'module'; import fs from 'fs';
const { chromium } = createRequire(import.meta.url)('playwright');
const b = await chromium.launch(); const p = await b.newPage(); const errs = []; p.on('pageerror', e => errs.push(e.message));
await p.route('**/data/calib_2026.json', r => r.fulfill({ status: 404, body: '' }));
await p.goto('http://localhost:8765/index_fit.html?debug#dash', { waitUntil: 'networkidle' }); await p.waitForTimeout(12000);
const data = JSON.parse(fs.readFileSync(process.argv[2] || 'latest_1423.json'));
const res = await p.evaluate(async (d) => { window.__atlas.loadLive(d); const F = window.__fed; await F.ensurePref(); const eid = F.LIVE.election; await F.ensureHtv(eid); await F.ensureHtv(F.HTV_BASE);
  const base = F.HTV()[F.HTV_BASE]; const B = F.BALLOT(); const mp = (x) => (F.D && x) || x;
  const tilt = (W, party, th) => { if (!th) return W; const o = {}; for (const [k, row] of Object.entries(W)) { o[k] = row; if (row[party] != null && k !== party) o[k] = { ...row, [party]: row[party] * Math.exp(th) }; } return o; };
  const run = (s, half, th) => { const W = tilt(F.prefWeights(eid, s.cid).W, s.tp, th); const { final } = F.simulateCount(half.fps, W, new Set(s.ids), { cards: s.cards, pairwise: s.cards && base ? base.pairwise : null, adj: B && B.model, adjScale: s.adj }); const a = final.get(s.ids[0]) || 0, z = final.get(s.ids[1]) || 0; return 100 * a / (a + z); };
  const fitTheta = (s, half) => { let lo = -3, hi = 3; const f = (t) => run(s, half, t) - half.real; let flo = f(lo), fhi = f(hi); if (flo * fhi > 0) return Math.abs(flo) < Math.abs(fhi) ? lo : hi; for (let i = 0; i < 22; i++) { const m = (lo + hi) / 2, fm = f(m); if (fm * flo <= 0) { hi = m; fhi = fm; } else { lo = m; flo = fm; } } return (lo + hi) / 2; };
  const seats = [];
  for (const [cid, c] of Object.entries(d.contests)) { const ids = c.tcp_pair || []; if (ids.length !== 2) continue; const P = Object.fromEntries(c.candidates.map(k => [k.candidate_id, k]));
    const bs = Object.entries(c.booths).filter(([, bt]) => bt.tcp && ids.every(i => bt.tcp[i] != null) && (bt.tcp[ids[0]] + bt.tcp[ids[1]]) > 0).sort((x, y) => x[0] < y[0] ? -1 : 1); if (bs.length < 4) continue;
    const mk = (list) => { const fp = {}, t = {}; for (const [, bt] of list) { for (const [k, v] of Object.entries(bt.fp)) fp[k] = (fp[k] || 0) + v; for (const i of ids) t[i] = (t[i] || 0) + bt.tcp[i]; } const tv = t[ids[0]] + t[ids[1]]; return { fps: Object.entries(fp).filter(([k, v]) => P[k] && v > 0).map(([k, v]) => ({ id: k, party: P[k].party, votes: v, cand: P[k] })), real: 100 * t[ids[0]] / tv, tv }; };
    // halves balanced by size: alternate booths in order of size
    const bySize = [...bs].sort((x, y) => (y[1].tcp[ids[0]] + y[1].tcp[ids[1]]) - (x[1].tcp[ids[0]] + x[1].tcp[ids[1]]));
    const h1 = mk(bySize.filter((_, i) => i % 2 === 0)), h2 = mk(bySize.filter((_, i) => i % 2 === 1));
    const tp = (() => { const q = P[ids[0]].party; return window.__fed && q; })();
    seats.push({ cid, seat: c.name, ids, pair: ids.map(i => P[i].party).join('-'), tp: (F.LIVE && P[ids[0]].party) ? (['LIB', 'NAT', 'ALP', 'GRN', 'ONP', 'IND', 'FFP', 'VSP', 'AJP', 'LCP', 'SAP', 'DHJ'].includes(P[ids[0]].party) ? P[ids[0]].party : 'OTH') : 'OTH', cards: F.seatCards(eid, cid), adj: F.adjScaleSeat(cid), h: [h1, h2] }); }
  const K = [10000, 20000, 40000, 80000, 160000]; const acc = { none: [], same: [] }; for (const k of K) { acc['add' + k] = []; acc['tilt' + k] = []; }
  const perSeat = [];
  for (const s of seats) for (const [src, tgt] of [[0, 1], [1, 0]]) { const A = s.h[src], T = s.h[tgt];
    const baseT = run(s, T, 0), errA = run(s, A, 0) - A.real, th = fitTheta(s, A);
    acc.none.push([baseT - T.real, T.tv]); acc.same.push([errA, baseT - T.real]);
    for (const k of K) { const w = A.tv / (A.tv + k); acc['add' + k].push([baseT - errA * w - T.real, T.tv]); acc['tilt' + k].push([run(s, T, th * w) - T.real, T.tv]); }
    if (src === 0) perSeat.push({ seat: s.seat, pair: s.pair, errA: +errA.toFixed(1), errB: +(baseT - T.real).toFixed(1), theta: +th.toFixed(2) }); }
  const summ = {}; for (const [k, v] of Object.entries(acc)) { if (k === 'same') continue; summ[k] = { MAE: +(v.reduce((a, x) => a + Math.abs(x[0]), 0) / v.length).toFixed(3), wMAE: +(v.reduce((a, x) => a + Math.abs(x[0]) * x[1], 0) / v.reduce((a, x) => a + x[1], 0)).toFixed(3) }; }
  const xs = acc.same.map(x => x[0]), ys = acc.same.map(x => x[1]); const mx = xs.reduce((a, v) => a + v, 0) / xs.length, my = ys.reduce((a, v) => a + v, 0) / ys.length;
  const corr = xs.reduce((a, v, i) => a + (v - mx) * (ys[i] - my), 0) / Math.sqrt(xs.reduce((a, v) => a + (v - mx) ** 2, 0) * ys.reduce((a, v) => a + (v - my) ** 2, 0));
  return { seats: seats.length, summ, corr, perSeat }; }, data);
console.log('errors', errs.slice(0, 2)); fs.writeFileSync('holdout.json', JSON.stringify(res, null, 1));
console.log('seats', res.seats, '| correlation of a seat\'s miss between its two halves:', res.corr.toFixed(2));
for (const [k, v] of Object.entries(res.summ)) console.log(k.padEnd(10), 'MAE', v.MAE, ' vote-weighted', v.wMAE);
await b.close();
