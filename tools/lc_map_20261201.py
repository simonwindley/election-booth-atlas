"""1 Dec 2026: the upper house on the main map, booth by booth.

The VEC counts upper-house votes by voting centre, and splits a centre serving two electorates ("Glenroy (Broadmeadows District)"),
so each centre is exactly one lower-house booth: same venue, same electorate. 2026 comes from the live feed (lc_latest.json); 2010-2022
from the VEC's booth-by-candidate files (lc_votes_<election>), already keyed by lower-house booth. Three map layers, in Booths and
Electorates: a party's upper-house share, the upper-house leader, and upper house minus lower house at the same booths.
Usage: python3 lc_map_20261201.py site/index.html
"""
import sys

p = sys.argv[1]
s = open(p, encoding='utf-8').read()
n0 = len(s)
if 'function lcBooths(' in s:
    sys.exit('already applied')


def rep(old, new, count=1):
    global s
    k = s.count(old)
    if k != count:
        sys.exit(f'expected {count} match(es), found {k}: {old[:90]!r}')
    s = s.replace(old, new)


# 1. data: upper-house votes by lower-house booth
rep("""function senateShares(eid, bid) {""",
"""// ---- the upper house at each booth (1 Dec 2026). The VEC counts upper-house votes by voting centre and splits a centre that serves two electorates
// ("Glenroy (Broadmeadows District)"), so each centre is one lower-house booth: same venue, same electorate. 2026 from the live feed; earlier
// elections from the VEC's booth-by-candidate files (lc_votes_<election>), already keyed by lower-house booth.
const LCB = { key: null, by: new Map(), votes: {} };
const LCB_FILES = ['vic2010', 'vic2014', 'vic2018', 'vic2022'];
const lcNorm = (s) => String(s || '').toLowerCase().replace(/[^a-z0-9]/g, '');
const lcFamOf = (party) => (party === 'LIB' || party === 'NAT') ? 'COAL' : (PARTIES.includes(party) ? party : 'OTH');
async function ensureLcBooths(eid) {
  await Promise.all([ensureLcx(), ensureLc()]);
  if (eid !== LIVE.election && LCB_FILES.includes(eid) && !LCB.votes[eid]) LCB.votes[eid] = await table('lc_votes_' + eid);
}
function lcBooths(eid) {
  const live = eid === LIVE.election;
  const key = eid + '|' + (live ? (LIVE.lcAt || '') : (LCB.votes[eid] ? 'f' : '-'));
  if (LCB.key === key) return LCB.by;
  const by = new Map();
  if (live && LIVE.lc && LIVE.lc.regions) {
    const dByName = new Map(D.contests.filter(c => c.election_id === eid && c.house !== 'LC').map(c => [String(c.contest_name).toLowerCase(), c.contest_id]));
    const bByD = new Map(); for (const b of D.booths) if (b.election_id === eid && b.booth_type === 'ordinary') { const m = bByD.get(b.contest_id) || bByD.set(b.contest_id, new Map()).get(b.contest_id); m.set(lcNorm(b.booth_name), b.booth_id); }
    for (const [rid, r] of Object.entries(LIVE.lc.regions)) {
      const fam = new Map((r.groups || []).map(g => [g.group_id, lcParty(g.name)]));
      const dists = (LCX.regions && LCX.regions[rid] && LCX.regions[rid].districts) || [];
      for (const b of Object.values(r.booths || {})) {
        if (b.type !== 'ordinary' || !b.reported || !b.fp) continue;
        const m = /^(.*?)\\s*\\(([^)]+) District\\)\\s*$/.exec(b.name || ''); let bid = null;
        if (m) { const cid = dByName.get(m[2].toLowerCase()); bid = cid && bByD.get(cid) ? bByD.get(cid).get(lcNorm(m[1])) || null : null; }
        else { const hits = dists.map(cid => bByD.get(cid) && bByD.get(cid).get(lcNorm(b.name))).filter(Boolean); if (hits.length === 1) bid = hits[0]; }
        if (!bid) continue;
        const o = { formal: 0, f: {}, rid }; for (const [gid, v] of Object.entries(b.fp)) { const q = fam.get(gid) || 'OTH'; o.f[q] = (o.f[q] || 0) + (v || 0); o.formal += v || 0; }
        if (o.formal) by.set(bid, o);
      }
    }
  } else if (LCB.votes[eid] && LC.loaded) {
    const party = new Map(LC.candidates.filter(c => c.election_id === eid).map(c => [c.candidate_id, lcFamOf(c.party)]));
    for (const r of LCB.votes[eid]) { if (r.booth_type !== 'ordinary') continue; const o = by.get(r.booth_id) || by.set(r.booth_id, { formal: 0, f: {}, rid: r.contest_id }).get(r.booth_id);
      const q = party.get(r.candidate_id) || 'OTH'; o.f[q] = (o.f[q] || 0) + (r.votes || 0); o.formal += r.votes || 0; }
  }
  LCB.key = key; LCB.by = by; return by;
}
// upper and lower house at the same booths: one booth, or every matched election-day booth in an electorate
function lcAt(eid, bids) {
  const by = lcBooths(eid); const u = { formal: 0, f: {} }, l = { formal: 0, f: {} }; let n = 0;
  for (const bid of bids) { const o = by.get(bid); if (!o) continue; const ps = partyShares(eid, bid); if (!ps.formal) continue; n++;
    u.formal += o.formal; for (const [q, v] of Object.entries(o.f)) u.f[q] = (u.f[q] || 0) + v;
    l.formal += ps.formal; for (const q of PARTIES) if (ps[q]) { const k = q === 'IND' ? 'OTH' : q; l.f[k] = (l.f[k] || 0) + ps[q].votes; } }   // independents count as others, as on the upper-house ballot
  return n ? { n, u, l } : null;
}
function lcMetric(eid, bids, unitWord) {
  const p = state.party; const L = lcAt(eid, bids);
  if (!L) return { v: null, cat: null, label: 'Upper house', text: eid.startsWith('vic') ? (eid === LIVE.election ? `not counted yet at this ${unitWord}` : `no upper-house booth figures for this ${unitWord}`) : 'state elections only' };
  const us = (q) => (L.u.f[q] || 0) / L.u.formal, ls = (q) => (L.l.f[q] || 0) / L.l.formal;
  if (state.metric === 'lclead') { let best = null; for (const q of PARTIES) if (L.u.f[q] && (!best || L.u.f[q] > L.u.f[best])) best = q; return { cat: best, strength: best ? us(best) : 0, label: 'Leads the upper house', text: best ? `${PARTY_NAME[best]} ${pct(us(best))}` : '–' }; }
  if (state.metric === 'lc') return { v: us(p), label: `${PARTY_NAME[p]} upper house`, text: `${pct(us(p))} (lower house ${pct(ls(p))})` };
  const d = us(p) - ls(p); return { v: d, label: `${PARTY_NAME[p]}, upper minus lower`, text: `${d >= 0 ? '+' : '−'}${(100 * Math.abs(d)).toFixed(1)} pts (upper ${pct(us(p))}, lower ${pct(ls(p))})` };
}
function senateShares(eid, bid) {""")

# 2. booth and electorate values
rep("""  if (state.metric === 'census') { const b = idx.boothsByKey.get(eid + '|' + bid) || {};""",
"""  if (state.metric === 'lc' || state.metric === 'lcgap' || state.metric === 'lclead') return lcMetric(eid, [bid], 'booth');
  if (state.metric === 'census') { const b = idx.boothsByKey.get(eid + '|' + bid) || {};""")
rep("""  if (state.metric === 'census') { const set = demogSet(eid)""",
"""  if (state.metric === 'lc' || state.metric === 'lcgap' || state.metric === 'lclead') return lcMetric(eid, D.booths.filter(b => b.election_id === eid && b.contest_id === cid && b.booth_type === 'ordinary').map(b => b.booth_id), 'electorate');
  if (state.metric === 'census') { const set = demogSet(eid)""")
# the 2026 before-the-count and uncounted-booth guards don't apply to these layers
rep("""if (eid === LIVE.election && !LIVE.available && !['census', 'senate'].includes(state.metric))""",
    """if (eid === LIVE.election && !LIVE.available && !['census', 'senate', 'lc', 'lcgap', 'lclead'].includes(state.metric))""", count=2)

# 3. load before drawing, and the legends
rep("""  if (state.metric === 'senate') await ensureSenate();
  if (state.metric === 'census') {""",
"""  if (state.metric === 'senate') await ensureSenate();
  if (state.metric === 'lc' || state.metric === 'lcgap' || state.metric === 'lclead') await ensureLcBooths(state.election);
  if (state.metric === 'census') {""")
rep("""  } else if (state.metric === 'primary' || state.metric === 'tcpwin' || state.metric === 'projwin') {""",
"""  } else if (state.metric === 'lclead') {
    const lo = 0.2, hi = 0.5;
    colorOf = (x) => { if (!x.m.cat) return null; const t = Math.max(0, Math.min(1, ((x.m.strength || 0) - lo) / (hi - lo))); return mix(css('--map-bg'), partyColor(x.m.cat), 0.45 + 0.55 * t); };
    legend = h('div'); legend.append(h('h4', {}, 'Leads the upper house'), h('div', { class: 'swatches' }, ...PARTIES.filter(q => q !== 'IND').map(q => h('div', { class: 'swatch' }, h('i', { style: `background:${partyColor(q)}` }), PARTY_NAME[q]))),
      h('div', { class: 'hint', style: 'margin-top:6px' }, `The group with the most upper-house first preferences at each ${unitWord}, above and below the line together; deeper where it polled more (${pct(lo, 0)} to ${pct(hi, 0)}+). ${eid === LIVE.election ? 'Election-day votes counted so far; blank where the upper house isn\\'t counted yet.' : 'Election-day votes.'}`));
  } else if (state.metric === 'lcgap') {
    const vs = vals.map(x => x.m.v).filter(v => v != null); const lim = Math.max(0.03, quantile(vs.map(Math.abs), 0.95) || 0.05);
    colorOf = (x) => x.m.v == null ? null : divColor(state.party, x.m.v, lim);
    const n = vs.length, up = vs.filter(v => v > 0).length;
    legend = legendRamp(`${PARTY_NAME[state.party]}: upper house minus lower house`, [NEG(), css('--surface-2'), partyColor(state.party)], [pts(-lim, 0) + ' pts', '0', pts(lim, 0) + ' pts'],
      `${n ? `Higher in the upper house at ${up} of ${n} ${unitWord}s. ` : ''}The party's upper-house first preferences minus its lower-house first preferences, from the same voters at the same election-day booths${byContest ? ', added up across the electorate' : ''}. Upper house: all its groups, above and below the line. ${eid === LIVE.election ? 'Counted so far; blank where the upper house isn\\'t counted yet.' : ''}`, null);
  } else if (state.metric === 'primary' || state.metric === 'tcpwin' || state.metric === 'projwin') {""")
rep("""  } else if (state.metric === 'share' || state.metric === 'tcp' || state.metric === 'senate') {""",
    """  } else if (state.metric === 'share' || state.metric === 'tcp' || state.metric === 'senate' || state.metric === 'lc') {""")
rep("""state.metric === 'senate' ? 'Senate primary vote (above + below the line)' : 'primary vote'}`""",
    """state.metric === 'senate' ? 'Senate primary vote (above + below the line)' : state.metric === 'lc' ? 'upper-house primary vote (above + below the line)' : 'primary vote'}`""")

# 4. the menu and the one-line hints
rep("""              <option value="senate">Party Senate primary share (federal elections)</option>""",
"""              <option value="senate">Party Senate primary share (federal elections)</option>
            </optgroup>
            <optgroup label="Upper house (state elections)">
              <option value="lclead">Leader in the upper house</option>
              <option value="lc">Party upper-house share</option>
              <option value="lcgap">Party upper house minus lower house, same booths</option>
            </optgroup>
            <optgroup label="More context">""")
rep("""  senate: 'The party\\'s Senate (upper house) vote at the same booths.',""",
"""  senate: 'The party\\'s Senate (upper house) vote at the same booths.',
  lclead: 'Who tops the upper-house (Legislative Council) vote at each booth, from the VEC\\'s count by voting centre.',
  lc: 'The chosen party\\'s upper-house (Legislative Council) first-preference share at each booth, from the VEC\\'s count by voting centre.',
  lcgap: 'The chosen party\\'s upper-house share minus its lower-house share, from the same voters at the same booths: where people split their vote.',""")

rep("""el('f-party').hidden = state.metric === 'primary' ||""", """el('f-party').hidden = state.metric === 'primary' || state.metric === 'lclead' ||""")
# vote-type buttons don't apply to the upper-house layers (election-day voting centres only)
rep("""f.hidden = !night || state.unit === 'lc' || !(booth || VT_METRICS.includes(state.metric));""",
    """f.hidden = !night || state.unit === 'lc' || ['lc', 'lcgap', 'lclead'].includes(state.metric) || !(booth || VT_METRICS.includes(state.metric));""")

open(p, 'w', encoding='utf-8').write(s)
print('patched', p, n0, '->', len(s))
