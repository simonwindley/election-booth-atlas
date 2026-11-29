// 2022 test: does a seat tilt learned from the final two-candidate result also improve that seat's earlier transfers (different contests in the same count)?
import { createRequire } from 'module'; import fs from 'fs';
const { chromium } = createRequire(import.meta.url)('playwright');
const b = await chromium.launch(); const p = await b.newPage(); const errs = []; p.on('pageerror', e => errs.push(e.message));
await p.goto('http://localhost:8765/index_fit.html?debug#dash', { waitUntil: 'networkidle' }); await p.waitForTimeout(12000);
const res = await p.evaluate(async () => { const F = window.__fed; await F.ensurePref(); const eid = 'vic2022'; await F.ensureHtv(eid); await F.ensureHtv(F.HTV_BASE);
  const base = F.HTV()[F.HTV_BASE]; const B = F.BALLOT(); const W0 = F.prefWeights(eid).W; const known = new Set(Object.keys(W0));
  const tilt = (W, party, th) => { if (!th) return W; const o = {}; for (const [k, row] of Object.entries(W)) { o[k] = row; if (row[party] != null && k !== party) o[k] = { ...row, [party]: row[party] * Math.exp(th) }; } return o; };
  const out = { n: 0, base: { ae: 0, w: 0, pairOk: 0 }, K: {} }; const Ks = [0, 10000, 40000]; for (const k of Ks) out.K[k] = { ae: 0, w: 0, pairOk: 0 };
  for (const cid of [...new Set(F.D.dop.filter(d => d.election_id === eid).map(d => d.contest_id))]) { const off = F.dopCounts(F.D.dop, eid, cid); if (!off || off.counts.length < 3) continue;
    const last = off.counts[off.counts.length - 1].totals; const fin = Object.entries(last).filter(([, v]) => v > 0); if (fin.length !== 2) continue;
    const fps = Object.entries(off.counts[0].totals).filter(([, v]) => v > 0).map(([id, v]) => { const c = F.cbcCand(eid, cid, id); return { id, party: c.party, votes: v, cand: c }; });
    const steps = off.counts.slice(1); const order = steps.map(s => s.out); const ids = fin.map(x => x[0]); const pA = fps.find(f => f.id === ids[0]).party; const tp = known.has(pA) ? pA : 'OTH';
    const cards = F.seatCards(eid, cid); const opt = (x) => ({ cards, pairwise: cards && base ? (base.pairwise_prev || base.pairwise) : null, adj: B && B.model, adjScale: 1, ...x });
    const realA = 100 * fin[0][1] / (fin[0][1] + fin[1][1]); const tv = fin[0][1] + fin[1][1];
    const forced = (th) => { const { final } = F.simulateCount(fps, tilt(W0, tp, th), new Set(ids), opt()); return 100 * final.get(ids[0]) / (final.get(ids[0]) + final.get(ids[1])); };
    let lo = -3, hi = 3, flo = forced(lo) - realA; for (let i = 0; i < 22; i++) { const m = (lo + hi) / 2, fm = forced(m) - realA; if (fm * flo <= 0) hi = m; else { lo = m; flo = fm; } } const th = (lo + hi) / 2;
    // the earlier transfers: every exclusion but the last (the last one makes the final result the tilt was fitted to)
    const stepScore = (thx, acc) => { const W = tilt(W0, tp, thx); const { ladder } = F.simulateCount(fps, W, null, opt({ order })); ladder.slice(0, -1).forEach((st, i) => { const r = steps[i]; if (!r || r.out !== st.id || !r.moved) return; const pt = Object.values(st.to).reduce((a, v) => a + v, 0) || 1; const ww = Math.min(1, r.moved / 2000); for (const id of Object.keys(st.to)) { acc.ae += ww * Math.abs(100 * (st.to[id] / pt - (r.to[id] || 0) / r.moved)); acc.w += ww; } });
      const nat = F.simulateCount(fps, W, null, opt()); if (ids.every(i => nat.final.has(i))) acc.pairOk++; };
    stepScore(0, out.base); for (const k of Ks) stepScore(th * tv / (tv + k), out.K[k]); out.n++; }
  return out; });
console.log('errors', errs.slice(0, 2)); const f = (a) => `earlier-transfer MAE ${(a.ae / a.w).toFixed(2)}, right final pair ${a.pairOk}`;
console.log('seats', res.n); console.log('no tilt      ', f(res.base)); for (const [k, v] of Object.entries(res.K)) console.log(('tilt k=' + k).padEnd(13), f(v));
await b.close();
