// Fitting preference flows from full distributions of preferences (DoP), tested on 2022:
// fit flow multipliers on the DoPs of half the 2022 seats, test on the other half (each exclusion's transfer split, and the final two-candidate result).
import { createRequire } from 'module'; import fs from 'fs';
const { chromium } = createRequire(import.meta.url)('playwright');
const b = await chromium.launch(); const p = await b.newPage(); const errs = []; p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.text().startsWith('FIT')) console.log(m.text()); });
await p.goto('http://localhost:8765/index_fed4.html?debug#dash', { waitUntil: 'networkidle' }); await p.waitForTimeout(12000);
const res = await p.evaluate(async () => { const F = window.__fed; await F.ensurePref(); const eid = 'vic2022'; await F.ensureHtv(eid); await F.ensureHtv(F.HTV_BASE); await F.ensureHtv('vic2026');
  const base = F.HTV()[F.HTV_BASE]; const B = F.BALLOT();
  const W0 = F.prefWeights(eid).W;   // 2018 state + 2019 federal flows: an honest out-of-sample start
  const PREFj = await fetch('data/pref_flows.json').then(r => r.json()); const Wins = PREFj.per_election && PREFj.per_election.vic2022 && PREFj.per_election.vic2022.weights;   // fitted on 2022 itself: a ceiling
  const cids = [...new Set(F.D.dop.filter(d => d.election_id === eid).map(d => d.contest_id))];
  const S = [];
  for (const cid of cids) { const off = F.dopCounts(F.D.dop, eid, cid); if (!off || off.counts.length < 2) continue;
    const c0 = off.counts[0].totals; const fps = Object.entries(c0).filter(([, v]) => v > 0).map(([id, v]) => { const c = F.cbcCand(eid, cid, id); return { id, party: c.party, votes: v, cand: c }; });
    const steps = off.counts.slice(1).map((s, i) => ({ out: s.out, moved: s.moved, to: s.to, prev: off.counts[i].totals }));
    const order = steps.map(s => s.out); const last = off.counts[off.counts.length - 1].totals; const fin = Object.entries(last).filter(([, v]) => v > 0);
    if (fin.length !== 2) continue;
    const cards = F.seatCards(eid, cid);
    S.push({ cid, fps, steps, order, final: fin, cards }); }
  const LEFT = ['VSP', 'AJP', 'LCP'], IO = ['IND', 'OTH', 'SAP', 'DHJ'], CO = ['LIB', 'NAT'];
  const PAR = [['ONP→Coalition', [['ONP'], CO]], ['ONP→GRN', [['ONP'], ['GRN']]], ['ONP→IND', [['ONP'], ['IND']]],
    ['Coalition→GRN', [CO, ['GRN']]], ['Coalition→ONP', [CO, ['ONP']]], ['Coalition→IND', [CO, ['IND']]],
    ['ALP→ONP', [['ALP'], ['ONP']]], ['ALP→Coalition', [['ALP'], CO]], ['ALP→IND', [['ALP'], ['IND']]], ['GRN→ONP', [['GRN'], ['ONP']]], ['GRN→Coalition', [['GRN'], CO]], ['GRN→IND', [['GRN'], ['IND']]],
    ['Left minors→ONP', [LEFT, ['ONP']]], ['Left minors→Coalition', [LEFT, CO]], ['IND/OTH→ONP', [IO, ['ONP']]], ['IND/OTH→Coalition', [IO, CO]], ['IND/OTH→GRN', [IO, ['GRN']]],
    ['FFP→ONP', [['FFP'], ['ONP']]], ['FFP→Coalition', [['FFP'], CO]]];
  const mkW = (W, m) => { const out = {}; for (const [s, row] of Object.entries(W)) out[s] = { ...row }; PAR.forEach(([n, [ss, dd]], i) => { for (const s of ss) for (const x of dd) if (out[s] && out[s][x] != null) out[s][x] *= m[i]; }); return out; };
  const opts = (s, extra) => ({ cards: s.cards, pairwise: s.cards && base ? (base.pairwise_prev || base.pairwise) : null, adj: B && B.model, adjScale: 1, ...extra });
  // step errors: replay the VEC's exclusion order and compare each transfer split (points, weighted by pile size)
  const stepErr = (W, s, mode = 'cap') => { const { ladder } = F.simulateCount(s.fps, W, null, opts(s, { order: s.order })); let e = 0, w = 0, n = 0, ae = 0;
    ladder.forEach((st, i) => { const real = s.steps[i]; if (!real || real.out !== st.id || !real.moved) return; const pt = Object.values(st.to).reduce((a, v) => a + v, 0) || 1; if (mode === 'none') return; const ww = mode === 'prop' ? real.moved / 2000 : Math.min(1, real.moved / 2000);
      for (const id of Object.keys(st.to)) { const d = 100 * (st.to[id] / pt - (real.to[id] || 0) / real.moved); e += ww * d * d; ae += ww * Math.abs(d); w += ww; n++; } });
    return { sse: e, w, ae, n }; };
  const finalErr = (W, s) => { const ids = s.final.map(x => x[0]); const { final } = F.simulateCount(s.fps, W, null, opts(s)); const got = [...final.keys()];
    if (!ids.every(i => got.includes(i))) return { pairMiss: 1, err: null }; const a = final.get(ids[0]), z = final.get(ids[1]); const real = 100 * s.final[0][1] / (s.final[0][1] + s.final[1][1]); return { pairMiss: 0, err: 100 * a / (a + z) - real }; };
  const evalSet = (W, set) => { let sse = 0, w = 0, ae = 0, fe = 0, fn = 0, pm = 0; for (const s of set) { const r = stepErr(W, s); sse += r.sse; w += r.w; ae += r.ae; const f = finalErr(W, s); pm += f.pairMiss; if (f.err != null) { fe += Math.abs(f.err); fn++; } } return { stepMAE: ae / w, stepRMSE: Math.sqrt(sse / w), finalMAE: fe / fn, pairMiss: pm, n: set.length }; };
  const fit = (Wb, set, lam, mode = 'cap', fw = 0) => { let V = PAR.map(() => 0); const obj = (V) => { const W = mkW(Wb, V.map(Math.exp)); let e = 0; for (const s of set) { e += stepErr(W, s, mode).sse; if (fw) { const f = finalErr(W, s); e += fw * (f.err == null ? 100 : f.err * f.err); } } return e + lam * V.reduce((a, v) => a + v * v, 0); }; let best = obj(V);
    for (let step = 0.5; step > 0.03; step /= 2) { let imp = true, it = 0; while (imp && it++ < 6) { imp = false; for (let i = 0; i < V.length; i++) for (const dl of [step, -step]) { const T = [...V]; T[i] = Math.max(Math.log(0.05), Math.min(Math.log(20), T[i] + dl)); const o = obj(T); if (o < best - 1e-6) { best = o; V = T; imp = true; } } } }
    return V.map(Math.exp); };
  const out = { seats: S.length, steps: S.reduce((a, s) => a + s.steps.length, 0), folds: [] };
  // two halves; also a "quarter in" test (fit on 25% of seats) to mimic the first distributions landing
  const half = S.map((_, i) => (i * 7) % 2);
  for (const [label, trainF] of [['half A -> half B', (i) => half[i] === 0], ['half B -> half A', (i) => half[i] === 1], ['quarter -> rest', (i) => (i * 7) % 4 === 0]]) {
    const tr = S.filter((_, i) => trainF(i)), te = S.filter((_, i) => !trainF(i));
    const r = { label, train: tr.length, test: te.length, start: evalSet(W0, te) };
    for (const [k, mode, fw] of [['cap', 'cap', 0], ['prop', 'prop', 0], ['cap+final', 'cap', 20], ['final_only', 'none', 1]]) { const m = fit(W0, tr, 50, mode, fw); r[k] = evalSet(mkW(W0, m), te); r['params_' + k] = PAR.map(([n], i) => [n, +m[i].toFixed(2)]); }
    if (Wins) r.ceiling_in_sample = evalSet(Wins, te);
    out.folds.push(r); console.log('FIT', JSON.stringify({ label, start: r.start, cap: r.cap, prop: r.prop, capfinal: r['cap+final'], final_only: r.final_only, ceil: r.ceiling_in_sample })); }
  return out; });
console.log('errors', errs.slice(0, 3)); fs.writeFileSync('fitdop2.json', JSON.stringify(res, null, 1)); console.log('seats', res.seats, 'steps', res.steps);
await b.close();
