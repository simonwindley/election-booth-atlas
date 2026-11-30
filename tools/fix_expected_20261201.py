"""Fix 1 Dec 2026: anchor the projection's expected vote to this year's roll.

The bottom-up pool sizes overshot: the median seat expected formal votes equal to 93% of its roll, against 84% in 2022
(postal votes at 85% of applications, early votes as if all formal, election-day booths at their 2022 size, booths the
VEC never lists). So:
  1. once every election-day booth the VEC lists for a seat has reported, booths it doesn't list are left out;
  2. the votes still to come are scaled so the total matches this year's enrolment (VEC) x the seat's 2022 turnout
     less the ballots counted so far, never below the postal votes the VEC has already received;
     each pool's ballots use its own informal rate (the seat's count of that vote type, else the state's).
Usage: python3 fix_expected_20261201.py path/to/index.html
"""
import sys

p = sys.argv[1]
s = open(p, encoding='utf-8').read()
n0 = len(s)

def rep(old, new, count=1):
    global s
    k = s.count(old)
    if k != count:
        sys.exit(f'expected {count} match(es), found {k}: {old[:90]!r}')
    s = s.replace(old, new)

# 1. election-day loop: track votes still to come; skip booths the VEC doesn't list once all it lists are in
rep("""  let ordNoTcp = 0;   // expected votes at election-day booths with no two-candidate count yet (the self-correction below treats these as like the counted booths)
  for (const b of booths.filter(x => x.booth_type === 'ordinary')) { const p = projectBooth(cid, b); if (!p) continue; nb++; if (p.counted) nbc++; for (const g of PROJ_GROUPS) tot[g] += p.votes * p.shares[g]; expected += p.votes; if (p.counted) counted += p.votes;""",
"""  let ordNoTcp = 0;   // expected votes at election-day booths with no two-candidate count yet (the self-correction below treats these as like the counted booths)
  // votes still to come (all pools), by group, so they can be scaled to the roll below; and the postal votes already received but not yet counted
  const outT = {}; for (const g of PROJ_GROUPS) outT[g] = 0; let outV = 0, outB = 0, floorB = 0;   // formal votes, and ballots (formal + informal at each pool's own informal rate)
  // once every election-day booth the VEC lists for this seat has reported, booths it doesn't list won't report (Broadmeadows, 1 Dec 2026: 17 of 17 in, 5 more on our list)
  const lcOrd = lc && lc.booths ? Object.values(lc.booths).filter(x => x.type === 'ordinary') : []; const ordAllIn = lcOrd.length > 0 && lcOrd.every(x => x.reported);
  for (const b of booths.filter(x => x.booth_type === 'ordinary')) { if (ordAllIn && !b.reported) continue; const p = projectBooth(cid, b); if (!p) continue; nb++; if (p.counted) nbc++; for (const g of PROJ_GROUPS) tot[g] += p.votes * p.shares[g]; expected += p.votes; if (p.counted) counted += p.votes; else { outV += p.votes; outB += p.votes / (1 - projInf(cid, lc, 'ordinary')); for (const g of PROJ_GROUPS) outT[g] += p.votes * p.shares[g]; }""")

# 2. other pools: track their votes still to come, and the postal floor
rep("""    for (const g of PROJ_GROUPS) tot[g] += total * sh[g]; expected += total; counted += now.formal;
    pools.push({ type, label,""",
"""    for (const g of PROJ_GROUPS) tot[g] += total * sh[g]; expected += total; counted += now.formal;
    const left = total - now.formal; outV += left; outB += left / (1 - projInf(cid, lc, type)); for (const g of PROJ_GROUPS) outT[g] += left * sh[g];
    if (type === 'postal' && reg.postal_returned) floorB += Math.max(0, reg.postal_returned - projBallots(lc, 'postal'));
    pools.push({ type, label,""")

# 3. after the pools: scale the votes still to come to the roll
rep("""  // projected first preferences by candidate: each group's votes split among its candidates by the counted proportions (or equally)
  const cands = D.candidates.filter(x => x.election_id === eid && x.contest_id === cid);""",
"""  // anchor to the roll (1 Dec 2026): the pool sizes above overshoot (median seat 93% of its roll formal, against 84% in 2022), so the ballots still to come
  // are scaled to this year's enrolment (VEC) x the seat's 2022 turnout, less the ballots counted so far, never below the postals already received;
  // each pool's ballots are its formal votes at its own informal rate (this seat's count by vote type, else the state's: postals ~3%, early ~5%, booths ~6%)
  let anchor = null; const anc = projAnchor(cid, lc, eid);
  if (anc && outB > 0) { const countedB = lc && lc.total_votes ? lc.total_votes : counted; const wantB = Math.max(floorB, anc.ballots - countedB); const k = Math.max(0.25, Math.min(1.2, wantB / outB));
    for (const g of PROJ_GROUPS) tot[g] -= (1 - k) * outT[g]; expected = counted + outV * k;
    for (const q of pools) if (q.size != null) q.size = Math.round(q.counted + (q.size - q.counted) * k);
    anchor = { ...anc, k, before: counted + outV, floorBallots: floorB, countedBallots: countedB }; }
  // projected first preferences by candidate: each group's votes split among its candidates by the counted proportions (or equally)
  const cands = D.candidates.filter(x => x.election_id === eid && x.contest_id === cid);""")

rep("""counted, expected, countedShare: expected ? counted / expected : 0, seatSwing,""",
"""counted, expected, countedShare: expected ? counted / expected : 0, anchor, seatSwing,""")

# 4. the anchor and the informal rates
rep("""function projEnrolRatio(cid) {""",
"""// ballots expected in a seat: this year's enrolment (VEC) x the seat's 2022 turnout (votes cast / enrolled)
function projAnchor(cid, lc, eid) { const c = idx.contestById.get(eid + '|' + cid), c22 = contestIn('vic2022', cid, eid); const enrol = (lc && lc.enrolment) || (c && c.enrolment);
  if (!enrol || !c22 || !c22.enrolment || !c22.total_votes) return null; const turnout = c22.total_votes / c22.enrolment; return { ballots: enrol * turnout, enrol, turnout }; }
// ballots counted so far of one vote type in a seat (formal + informal)
function projBallots(lc, type) { let n = 0; if (lc && lc.booths) for (const b of Object.values(lc.booths)) if (b.type === type && b.reported) n += (b.informal || 0) + Object.values(b.fp || {}).reduce((a, v) => a + v, 0); return n; }
// informal rate for a vote type: this seat's count once 300 ballots of that type are in, else the state's count of that type, else the seat's overall rate
let PROJ_INF = { at: null, rates: null };
function projInf(cid, lc, type) {
  if (PROJ_INF.at !== (LIVE.fetchedAt || 'none')) { const agg = {}; for (const c of Object.values((LIVE.latest && LIVE.latest.contests) || {})) for (const b of Object.values(c.booths || {})) { if (!b.reported) continue; const f = Object.values(b.fp || {}).reduce((a, v) => a + v, 0); const a = agg[b.type] || (agg[b.type] = [0, 0]); a[0] += b.informal || 0; a[1] += f + (b.informal || 0); }
    const rates = {}; for (const [t, [i, n]] of Object.entries(agg)) if (n >= 5000) rates[t] = i / n; PROJ_INF = { at: LIVE.fetchedAt || 'none', rates }; }
  let i = 0, n = 0; if (lc && lc.booths) for (const b of Object.values(lc.booths)) if (b.type === type && b.reported) { i += b.informal || 0; n += (b.informal || 0) + Object.values(b.fp || {}).reduce((a, v) => a + v, 0); }
  const r = n >= 300 ? i / n : PROJ_INF.rates[type] != null ? PROJ_INF.rates[type] : lc && lc.total_votes ? (lc.informal || 0) / lc.total_votes : 0.05;
  return Math.max(0, Math.min(0.3, r)); }
function projEnrolRatio(cid) {""")

# 5. the late-count rule (a VEC two-candidate count with a different leader makes the seat "in doubt" once 85% is in) only when that count covers
#    at least half the formal votes counted (Dandenong, 1 Dec 2026: 1,859 two-candidate votes against 30,000+ counted)
rep("""if (pairDiff || (f >= 0.85 && pr && pr.pair[0].cand && top.cand && pr.pair[0].cand.candidate_id !== top.cand.candidate_id)) {""",
"""const tcpCover = lc && lc.formal ? (lc.tcp_total || []).reduce((a, x) => a + (x.votes || 0), 0) / lc.formal : 0; out.tcpCover = tcpCover;
      if (pairDiff || (f >= 0.85 && tcpCover >= 0.5 && pr && pr.pair[0].cand && top.cand && pr.pair[0].cand.candidate_id !== top.cand.candidate_id)) {""")

open(p, 'w', encoding='utf-8').write(s)
print('patched', p, n0, '->', len(s))
