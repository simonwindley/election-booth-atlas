// Refit of the 2026 preference-flow calibration from the VEC's counts.
//   node calib_fit.mjs <latest.json> [out.json]       (site/ served on CALIB_PORT, default 8765, with index_fit.html built by make_fitpage.py)
// Data: (1) two-candidate counts by booth, every seat without a full distribution yet (the booths' first preferences run through the model,
//       forced to the VEC's pair, against the counted two-candidate split);
//       (2) every published full distribution of preferences: each exclusion's transfer split (the VEC's own exclusion order replayed)
//       and the final two-candidate result run from first preferences.
// Parameters: multipliers on the 2026 blend's flows for groups of parties (starting at the current calibration) and the language beta.
// 4-fold cross-validation chooses the regularisation and says whether the refit beats the current calibration on seats it did not see.
import { createRequire } from 'module'; import fs from 'fs';
const { chromium } = createRequire(import.meta.url)('playwright');
const [inFile = 'eba/site/data/live/latest.json', outFile = 'calib_2026_candidate.json'] = process.argv.slice(2);
const b = await chromium.launch(); const p = await b.newPage(); const errs = []; p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.text().startsWith('FIT')) console.log(m.text()); });
await p.goto(`http://localhost:${process.env.CALIB_PORT || 8765}/index_fit.html?debug#dash`, { waitUntil: 'networkidle' }); await p.waitForTimeout(12000);
const data = JSON.parse(fs.readFileSync(inFile));
const res = await p.evaluate(async (d) => { window.__atlas.loadLive(d); const F = window.__fed; await F.ensurePref(); const eid = F.LIVE.election; await F.ensureHtv(eid); await F.ensureHtv(F.HTV_BASE);
  const PREFj = await fetch('data/pref_flows.json').then(r => r.json()); const B26 = (PREFj.blend_2026.onp_adjusted && PREFj.blend_2026.onp_adjusted.weights) || PREFj.blend_2026.weights;
  const base = F.HTV()[F.HTV_BASE]; const B = F.BALLOT(); const L = F.LOCAL_2026; const CO = ['LIB', 'NAT'], LEFT = ['VSP', 'AJP', 'LCP'], IO = ['IND', 'OTH', 'SAP', 'DHJ'];
  const opts = (s, extra) => ({ cards: s.cards, pairwise: s.cards && base ? base.pairwise : null, adj: B && B.model, adjScale: s.adj, ...extra });
  // ---- data
  const dopSeats = [], tcpSeats = [];
  for (const [cid, c] of Object.entries(d.contests)) { const P = Object.fromEntries(c.candidates.map(k => [k.candidate_id, k])); const cards = F.seatCards(eid, cid); const adj = F.adjScaleSeat(cid); const lang = F.LANG_LA22[cid];
    const off = F.dopCounts(F.D.dop, eid, cid);
    if (off && off.counts.length >= 2) { const last = off.counts[off.counts.length - 1].totals; const fin = Object.entries(last).filter(([, v]) => v > 0);
      if (fin.length === 2) { const fps = Object.entries(off.counts[0].totals).filter(([, v]) => v > 0).map(([id, v]) => ({ id, party: (P[id] || {}).party || 'OTH', votes: v, cand: P[id] || { candidate_id: id } }));
        dopSeats.push({ kind: 'dop', cid, seat: c.name, fps, cards, adj, lang, steps: off.counts.slice(1).map(s => ({ out: s.out, moved: s.moved, to: s.to })), order: off.counts.slice(1).map(s => s.out), final: fin }); continue; } }
    const ids = c.tcp_pair || []; if (ids.length !== 2) continue; const fp = {}, tcp = {}; let n = 0;
    for (const bt of Object.values(c.booths)) { if (!bt.tcp || ids.some(i => bt.tcp[i] == null)) continue; n++; for (const [k, v] of Object.entries(bt.fp)) fp[k] = (fp[k] || 0) + v; for (const i of ids) tcp[i] = (tcp[i] || 0) + bt.tcp[i]; }
    if (!n) continue; const tv = tcp[ids[0]] + tcp[ids[1]]; if (!tv) continue;
    tcpSeats.push({ kind: 'tcp', cid, seat: c.name, ids, pair: ids.map(i => (P[i] || {}).party), fps: Object.entries(fp).filter(([k, v]) => P[k] && v > 0).map(([k, v]) => ({ id: k, party: P[k].party, votes: v, cand: P[k] })), real: 100 * tcp[ids[0]] / tv, tv, cards, adj, lang }); }
  const S = [...tcpSeats, ...dopSeats];
  // ---- parameters: groups of (source, destination) cells; the start is the calibration in force (built-in or the current calib_2026.json)
  const PAR = [['ONP→Coalition', [['ONP'], CO]], ['ONP→GRN', [['ONP'], ['GRN']]], ['ONP→IND', [['ONP'], ['IND']]],
    ['Coalition→GRN', [CO, ['GRN']]], ['Coalition→ONP', [CO, ['ONP']]], ['Coalition→IND', [CO, ['IND']]],
    ['ALP→ONP', [['ALP'], ['ONP']]], ['ALP→Coalition', [['ALP'], CO]], ['ALP→IND', [['ALP'], ['IND']]], ['GRN→ONP', [['GRN'], ['ONP']]], ['GRN→Coalition', [['GRN'], CO]], ['GRN→IND', [['GRN'], ['IND']]],
    ['Left minors→ONP', [LEFT, ['ONP']]], ['Left minors→Coalition', [LEFT, CO]], ['IND/OTH→ONP', [IO, ['ONP']]], ['IND/OTH→Coalition', [IO, CO]], ['IND/OTH→GRN', [IO, ['GRN']]],
    ['FFP→ONP', [['FFP'], ['ONP']]], ['FFP→Coalition', [['FFP'], CO]]];
  const cur = (ss, dd) => { const vals = []; for (const s of ss) for (const x of dd) vals.push((F.CALIB_2026[s] && F.CALIB_2026[s][x]) || 1); return vals; };
  const startWarn = []; const m0 = PAR.map(([n, [ss, dd]]) => { const v = cur(ss, dd); if (Math.max(...v) - Math.min(...v) > 1e-9) startWarn.push(n); return v[0]; });
  const beta0 = L.beta; const NP = PAR.length; const V0 = [...m0.map(Math.log), beta0];
  const mkW = (V) => { const W = {}; for (const [s, row] of Object.entries(B26)) W[s] = { ...row }; PAR.forEach(([n, [ss, dd]], i) => { const m = Math.exp(V[i]); for (const s of ss) for (const x of dd) if (W[s] && W[s][x] != null) W[s][x] *= m; }); return W; };
  const loc = (W, s, beta) => { if (s.lang == null || !beta) return W; const f = Math.exp(beta * (s.lang - L.mu) / L.sd); const out = { ...W }; for (const k of CO) if (W[k] && W[k].ONP != null) out[k] = { ...W[k], ONP: W[k].ONP * f }; return out; };
  // sanity: at the start, the refit's weights equal the site's own
  let maxdiff = 0; { const W = mkW(V0); for (const s of S.slice(0, 15)) { const a = loc(W, s, beta0), z = F.prefWeights(eid, s.cid).W; for (const k of Object.keys(z)) for (const q of Object.keys(z[k])) maxdiff = Math.max(maxdiff, Math.abs((a[k] || {})[q] - z[k][q])); } }
  // ---- errors
  const tcpErr = (W, s, beta) => { const { final } = F.simulateCount(s.fps, loc(W, s, beta), new Set(s.ids), opts(s)); const a = final.get(s.ids[0]) || 0, z = final.get(s.ids[1]) || 0; return 100 * a / (a + z) - s.real; };
  const dopErr = (W, s, beta) => { const Ws = loc(W, s, beta); const { ladder } = F.simulateCount(s.fps, Ws, null, opts(s, { order: s.order })); let sse = 0, w = 0, ae = 0;
    ladder.forEach((st, i) => { const real = s.steps[i]; if (!real || real.out !== st.id || !real.moved) return; const pt = Object.values(st.to).reduce((a, v) => a + v, 0) || 1; const ww = Math.min(1, real.moved / 2000);
      for (const id of Object.keys(st.to)) { const dd = 100 * (st.to[id] / pt - (real.to[id] || 0) / real.moved); sse += ww * dd * dd; ae += ww * Math.abs(dd); w += ww; } });
    const ids = s.final.map(x => x[0]); const { final } = F.simulateCount(s.fps, Ws, null, opts(s)); const got = [...final.keys()]; const pairOk = ids.every(i => got.includes(i));
    const fe = pairOk ? 100 * final.get(ids[0]) / (final.get(ids[0]) + final.get(ids[1])) - 100 * s.final[0][1] / (s.final[0][1] + s.final[1][1]) : null;
    return { sse, w, ae, fe, pairOk }; };
  const FW = 20;   // weight of a distribution's final result relative to its transfer splits (chosen on the 2022 test)
  const loss = (V, set) => { const W = mkW(V); let e = 0; for (const s of set) { if (s.kind === 'tcp') { const r = tcpErr(W, s, V[NP]); e += r * r; } else { const r = dopErr(W, s, V[NP]); e += r.sse + FW * (r.fe == null ? 100 : r.fe * r.fe); } } return e; };
  const metrics = (V, set) => { const W = mkW(V); let t = 0, tn = 0, sa = 0, sw = 0, fa = 0, fn = 0, miss = 0;
    for (const s of set) { if (s.kind === 'tcp') { t += Math.abs(tcpErr(W, s, V[NP])); tn++; } else { const r = dopErr(W, s, V[NP]); sa += r.ae; sw += r.w; if (r.fe != null) { fa += Math.abs(r.fe); fn++; } if (!r.pairOk) miss++; } }
    return { tcpMAE: tn ? t / tn : null, tcpSeats: tn, dopStepMAE: sw ? sa / sw : null, dopFinalMAE: fn ? fa / fn : null, dopPairMiss: miss, dopSeats: set.length - tn }; };
  const fit = (set, lam) => { let V = [...V0]; const obj = (V) => loss(V, set) + lam * V.reduce((a, v, i) => a + (v - V0[i]) ** 2, 0); let best = obj(V);
    for (let step = 0.5; step > 0.02; step /= 2) { let imp = true, it = 0; while (imp && it++ < 8) { imp = false; for (let i = 0; i < V.length; i++) for (const dl of [step, -step]) { const T = [...V]; T[i] = i < NP ? Math.max(Math.log(0.05), Math.min(Math.log(20), T[i] + dl)) : Math.max(-1.5, Math.min(1.5, T[i] + dl)); const o = obj(T); if (o < best - 1e-6) { best = o; V = T; imp = true; } } } }
    return V; };
  // ---- cross-validation (folds by seat)
  const fold = S.map((_, i) => (i * 7) % 4); const cv = {};
  const comb = (m) => (m.tcpMAE || 0) * m.tcpSeats + (m.dopFinalMAE || 0) * m.dopSeats;   // seat-weighted final-result error, the thing projections live on
  for (const lam of [10, 40, 160]) { const agg = { refit: 0, current: 0 }; for (let k = 0; k < 4; k++) { const tr = S.filter((_, i) => fold[i] !== k), te = S.filter((_, i) => fold[i] === k); if (!te.length) continue; const V = fit(tr, lam); agg.refit += comb(metrics(V, te)); agg.current += comb(metrics(V0, te)); }
    cv[lam] = { refit: agg.refit / S.length, current: agg.current / S.length }; console.log('FIT cv', lam, JSON.stringify(cv[lam])); }
  const lam = +Object.entries(cv).sort((a, b) => a[1].refit - b[1].refit)[0][0]; const V = fit(S, lam);
  // ---- output in calib_2026.json form (multipliers on the 2026 blend, by source and destination)
  const multipliers = {}; PAR.forEach(([n, [ss, dd]], i) => { const m = +Math.exp(V[i]).toFixed(3); if (Math.abs(m - 1) < 0.005) return; for (const s of ss) for (const x of dd) if (B26[s] && B26[s][x] != null) { multipliers[s] = multipliers[s] || {}; multipliers[s][x] = m; } });
  const h2h = (W, src, a, z) => { const w = W[src]; return w && w[a] != null && w[z] != null ? +(100 * w[a] / (w[a] + w[z])).toFixed(0) : null; };
  const W0 = mkW(V0), W1 = mkW(V);
  return { fitted_at: new Date().toISOString(), data_fetched_at: d.fetched_at, label: dopSeats.length ? `two-candidate counts and ${dopSeats.length} full distribution${dopSeats.length === 1 ? '' : 's'} of preferences` : 'two-candidate counts',
    multipliers, local: { beta: +V[NP].toFixed(3), mu: L.mu, sd: L.sd },
    diagnostics: { tcpSeats: tcpSeats.length, dopSeats: dopSeats.length, lambda: lam, cv, beatsCurrentOutOfSample: cv[lam].refit < cv[lam].current, current: metrics(V0, S), refitInSample: metrics(V, S), startWarn, sanityMaxDiff: maxdiff,
      params: PAR.map(([n], i) => [n, +Math.exp(V0[i]).toFixed(2), +Math.exp(V[i]).toFixed(2)]), beta: [beta0, +V[NP].toFixed(2)],
      headToHead: [['ONP', 'LIB', 'ALP'], ['ALP', 'LIB', 'ONP'], ['GRN', 'LIB', 'ONP'], ['LIB', 'GRN', 'ALP'], ['LIB', 'ONP', 'ALP'], ['GRN', 'ALP', 'LIB'], ['ONP', 'IND', 'LIB'], ['ALP', 'IND', 'LIB'], ['FFP', 'ONP', 'LIB']].map(([s, a, z]) => [`${s}: ${a} over ${z}`, h2h(W0, s, a, z), h2h(W1, s, a, z)]),
      seats: S.map(s => s.kind === 'tcp' ? { seat: s.seat, kind: 'tcp', pair: s.pair.join('-'), real: +s.real.toFixed(1), current: +(s.real + tcpErr(W0, s, V0[NP])).toFixed(1), refit: +(s.real + tcpErr(W1, s, V[NP])).toFixed(1) } : { seat: s.seat, kind: 'dop', current: dopErr(W0, s, V0[NP]).fe, refit: dopErr(W1, s, V[NP]).fe }) } }; }, data);
console.log('errors', errs.slice(0, 3)); fs.writeFileSync(outFile, JSON.stringify(res, null, 1));
const D = res.diagnostics; console.log(`seats: ${D.tcpSeats} two-candidate, ${D.dopSeats} distributions | lambda ${D.lambda} | sanity ${D.sanityMaxDiff.toExponential(1)} | start warnings ${D.startWarn.join(', ') || 'none'}`);
console.log('current', JSON.stringify(D.current)); console.log('refit (in-sample)', JSON.stringify(D.refitInSample)); console.log('beats current out of sample:', D.beatsCurrentOutOfSample, JSON.stringify(D.cv[D.lambda]));
console.log(D.params.filter(x => x[1] !== x[2]).map(x => x.join(' ')).join('\n')); console.log('beta', D.beta.join(' -> ')); console.log(D.headToHead.map(x => x.join(' ')).join('\n'));
await b.close();
