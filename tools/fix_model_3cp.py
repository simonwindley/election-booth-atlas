"""Model (30 Nov 2026): use the VEC's three-candidate (3CP) counts in projectSeat.
Where the feed has c.tcp3 (from the poller) and there is no same-pair two-candidate hybrid, the counted booths' 3CP votes are used as they are
(real ballots); the model splits only the rest of the vote down to those three, moved by its own miss on the counted booths' first preferences
(scaled by the evidence, w = counted / (counted + 10,000), as for the two-candidate self-correction); then the third is excluded with the model's flows."""
import sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    c = s.count(old); assert c == n, (old[:90], c); s = s.replace(old, new)
rep("  const out = { cid, pools, fps, formal, tcp: hybrid ? { ...tcp, pair: hybrid.pair, hybrid } : tcp, counted, expected, countedShare: expected ? counted / expected : 0, seatSwing, boothsCounted: nbc, boothsListed: nb, cands };",
"""  // three-candidate counts (3CP): where the VEC has counted some booths down to three candidates, those ballots are used as they are; the model
  // splits only the rest down to the same three, corrected by its own miss on the counted booths' first preferences (w = counted / (counted + 10,000),
  // applied to three quarters of the rest: between the full weight for election-day booths and half for other votes), then the third is excluded
  // with the model's flows. Used only when there is no same-pair two-candidate count to work from.
  let hybrid3 = null;
  const t3 = lc && lc.tcp3;
  if (!hybrid && tcp && PREF && t3 && t3.cands && t3.cands.length === 3 && fps.length > 3 && t3.cands.every(id => fps.some(f => f.id === id))) {
    const ids3 = t3.cands, keep = new Set(ids3), cnt = {}, restFp = {}, cFp = {}; let n3 = 0;
    for (const id of ids3) cnt[id] = 0; for (const f of fps) restFp[f.id] = f.votes;
    for (const b of Object.values(lc.booths || {})) { if (!b.tcp3 || !b.fp || !Object.keys(b.fp).length) continue; n3++;
      for (const id of ids3) cnt[id] += b.tcp3[id] || 0;
      for (const [cnd, v] of Object.entries(b.fp)) { if (restFp[cnd] != null) restFp[cnd] = Math.max(0, restFp[cnd] - v); cFp[cnd] = (cFp[cnd] || 0) + v; } }
    const cTot = ids3.reduce((a, id) => a + cnt[id], 0);
    if (cTot > 0 && n3) {
      const pw = prefWeights(eid, cid); const cards = seatCards(eid, cid); const base = HTV[HTV_BASE];
      const opt = { cards, pairwise: cards && base ? base.pairwise : null, adj: BALLOT && BALLOT.model, adjScale: adjScaleSeat(cid) };
      const down3 = (list) => { const l = list.filter(f => f.votes > 0); return l.length > 3 ? simulateCount(l, pw.W, keep, opt).final : new Map(l.map(f => [f.id, f.votes])); };
      const rest = down3(fps.map(f => ({ ...f, votes: restFp[f.id] }))); const split = {}; for (const id of ids3) split[id] = rest.get(id) || 0;
      const restTot = ids3.reduce((a, id) => a + split[id], 0);
      const cm = down3(fps.filter(f => cFp[f.id] > 0).map(f => ({ ...f, votes: cFp[f.id] }))); const mT = ids3.reduce((a, id) => a + (cm.get(id) || 0), 0);
      let corr = null;
      if (mT > 0 && restTot > 0) { const w = cTot / (cTot + 10000), err = {}; for (const id of ids3) err[id] = (cm.get(id) || 0) / mT - cnt[id] / cTot;
        for (const id of ids3) split[id] = Math.max(0, split[id] - err[id] * w * 0.75 * restTot);
        const t = ids3.reduce((a, id) => a + split[id], 0); if (t > 0) for (const id of ids3) split[id] *= restTot / t;
        corr = { err, w }; }
      const three = ids3.map(id => ({ ...fps.find(f => f.id === id), votes: cnt[id] + split[id] }));
      const fin = simulateCount(three, pw.W, null, opt); const t = [...fin.final.values()].reduce((a, v) => a + v, 0);
      if (t > 0) { const pair = [...fin.final.entries()].map(([id, v]) => { const c = fps.find(f => f.id === id); return { cand: c.cand, party: c.party, votes: Math.round(v), share: v / t }; }).sort((x, y) => y.votes - x.votes);
        const T3 = three.reduce((a, f) => a + f.votes, 0);
        hybrid3 = { pair, booths: n3, counted: cTot, three: three.map(f => ({ cand: f.cand, party: f.party, votes: Math.round(f.votes), share: f.votes / T3 })).sort((x, y) => y.votes - x.votes), excluded: fin.ladder.length ? fin.ladder[fin.ladder.length - 1] : null, corr, modelPair: tcp.pair, printed: t3.printed }; } } }
  const out = { cid, pools, fps, formal, tcp: hybrid ? { ...tcp, pair: hybrid.pair, hybrid } : hybrid3 ? { ...tcp, pair: hybrid3.pair, hybrid3 } : tcp, counted, expected, countedShare: expected ? counted / expected : 0, seatSwing, boothsCounted: nbc, boothsListed: nb, cands };""")
open(p, 'w', encoding='utf-8').write(s); print('ok')
# seat-page note
s = open(p, encoding='utf-8').read()
old = "  if (P.tcp.hybrid) detail.append(h('div', { class: 'hint' }, `The VEC's two-candidate count is between the same two:"
assert s.count(old) == 1
s = s.replace(old, """  if (P.tcp.hybrid3) { const H = P.tcp.hybrid3; detail.append(h('div', { class: 'hint' }, `The VEC has counted ${fmt(H.counted)} votes at ${H.booths} ${H.booths === 1 ? 'place' : 'places'} down to three candidates (${H.three.map(x => candName(x.cand)).join(', ')}). Those are used as they are; the model takes the rest of the vote down to the same three${H.corr ? ', corrected by part of its miss on the counted places' : ''}, giving ${H.three.map(x => `${candName(x.cand)} ${pct(x.share)}`).join(', ')}, then excludes ${H.excluded ? candName(H.excluded.cand || H.excluded) : 'the third'} with its usual preference flows (the model alone would say ${candName(H.modelPair[0].cand)} ${pct(H.modelPair[0].share)}).`)); }
""" + old)
open(p, 'w', encoding='utf-8').write(s); print('note ok')
