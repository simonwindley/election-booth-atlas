"""1 Dec 2026: an "Others" drop-down on the map. With Others chosen, pick one minor party (Legalise Cannabis, Family First...)
for the first-preference share layer and the upper-house layers. Run after lc_map_20261201.py.
Usage: python3 others_sub_20261201.py site/index.html
"""
import sys

p = sys.argv[1]
s = open(p, encoding='utf-8').read()
n0 = len(s)
if 'function subShareBooth(' in s:
    sys.exit('already applied')
if 'function lcBooths(' not in s:
    sys.exit('apply lc_map_20261201.py first')


def rep(old, new, count=1):
    global s
    k = s.count(old)
    if k != count:
        sys.exit(f'expected {count} match(es), found {k}: {old[:90]!r}')
    s = s.replace(old, new)


# 1. helpers: one specific minor party's share, and the drop-down's contents
rep("""function lcMetric(eid, bids, unitWord) {""",
"""// ---- one specific minor party (the "Others" drop-down, 1 Dec 2026)
const SUB_NAME = { LCP: 'Legalise Cannabis', FFP: 'Family First', AJP: 'Animal Justice', SAP: 'Sustainable Australia', DLP: 'Labour DLP', LDP: 'Libertarians', SFF: 'Shooters, Fishers & Farmers',
  DEM: 'Australian Democrats', ACP: 'Citizens Party', DHJ: "Derryn Hinch's Justice", UAP: 'United Australia', FUS: 'Fusion', RSN: 'Reason', HAP: 'Health Australia', TMP: 'Transport Matters', NDP: 'New Democrats',
  CYA: 'Companions and Pets', FRP: 'Freedom Party', LCV: 'Legalise Cannabis', SAL: 'Socialist Alliance', AFP: 'Federation Party' };
const subOn = () => state.party === 'OTH' && !!state.sub;
const subName = (c) => SUB_NAME[c] || c;
function subShareBooth(eid, bid, code) { const rows = idx.sharesByBooth.get(eid + '|' + bid) || []; let v = 0, t = 0; for (const r of rows) { t += r.votes; if (r.party === code) v += r.votes; } return t ? v / t : null; }
function subShareContest(eid, cid, code) { const rows = idx.contestParty.get(eid + '|' + cid) || []; let v = 0, t = 0; for (const r of rows) { if (r.party === 'INFORMAL') continue; t += r.votes; if (r.party === code) v += r.votes; } return t ? v / t : null; }
const SUB_MAJOR = new Set(['ALP', 'LIB', 'NAT', 'COAL', 'GRN', 'ONP', 'VSP', 'IND', 'OTH', 'INFORMAL']);
function subOptions(eid) {   // the minor parties on this election's ballots: lower house (party codes in the results) and, for the upper-house layers, its groups
  const lower = new Map(), upper = new Map();
  for (const r of (D.contest_party || [])) if (r.election_id === eid && !SUB_MAJOR.has(r.party)) lower.set(r.party, (lower.get(r.party) || 0) + r.votes);
  if (!lower.size) for (const [k, rows] of idx.contestParty) if (k.startsWith(eid + '|')) for (const r of rows) if (!SUB_MAJOR.has(r.party)) lower.set(r.party, (lower.get(r.party) || 0) + r.votes);
  if (eid === LIVE.election && LIVE.lc && LIVE.lc.regions) { for (const r of Object.values(LIVE.lc.regions)) for (const g of r.groups || []) if (!SUB_MAJOR.has(g.party)) upper.set(g.party, (upper.get(g.party) || 0) + (g.votes || 0)); }
  else if (LC.loaded) for (const g of LC.groups) if (g.election_id === eid && !SUB_MAJOR.has(g.party)) upper.set(g.party, (upper.get(g.party) || 0) + (g.total || 0));
  return { lower, upper };
}
function syncSub() {
  const sel = el('sel-sub'); if (!sel) return; const lcm = ['lc', 'lcgap'].includes(state.metric);
  const show = state.party === 'OTH' && (state.metric === 'share' || lcm); sel.hidden = !show; if (!show) return;
  const { lower, upper } = subOptions(state.election); const m = lcm ? upper : lower; const key = state.election + '|' + (lcm ? 'u' : 'l') + '|' + [...m.keys()].join(',');
  if (sel.dataset.key !== key) { sel.dataset.key = key; sel.innerHTML = '';
    sel.append(h('option', { value: '' }, 'All others together'), ...[...m.entries()].sort((a, b) => b[1] - a[1]).map(([c]) => h('option', { value: c }, subName(c)))); }
  if (state.sub && !m.has(state.sub)) state.sub = ''; sel.value = state.sub || '';
}
function lcMetric(eid, bids, unitWord) {""")

# 2. per-party-code tallies alongside the families, for the upper-house layers
rep("""        const o = { formal: 0, f: {}, rid }; for (const [gid, v] of Object.entries(b.fp)) { const q = fam.get(gid) || 'OTH'; o.f[q] = (o.f[q] || 0) + (v || 0); o.formal += v || 0; }""",
"""        const code = new Map((r.groups || []).map(g => [g.group_id, g.party]));
        const o = { formal: 0, f: {}, c: {}, rid }; for (const [gid, v] of Object.entries(b.fp)) { const q = fam.get(gid) || 'OTH', k = code.get(gid) || 'OTH'; o.f[q] = (o.f[q] || 0) + (v || 0); o.c[k] = (o.c[k] || 0) + (v || 0); o.formal += v || 0; }""")
rep("""    for (const r of LCB.votes[eid]) { if (r.booth_type !== 'ordinary') continue; const o = by.get(r.booth_id) || by.set(r.booth_id, { formal: 0, f: {}, rid: r.contest_id }).get(r.booth_id);
      const q = party.get(r.candidate_id) || 'OTH'; o.f[q] = (o.f[q] || 0) + (r.votes || 0); o.formal += r.votes || 0; }""",
"""    const raw = new Map(LC.candidates.filter(c => c.election_id === eid).map(c => [c.candidate_id, c.party]));
    for (const r of LCB.votes[eid]) { if (r.booth_type !== 'ordinary') continue; const o = by.get(r.booth_id) || by.set(r.booth_id, { formal: 0, f: {}, c: {}, rid: r.contest_id }).get(r.booth_id);
      const q = party.get(r.candidate_id) || 'OTH', k = raw.get(r.candidate_id) || 'OTH'; o.f[q] = (o.f[q] || 0) + (r.votes || 0); o.c[k] = (o.c[k] || 0) + (r.votes || 0); o.formal += r.votes || 0; }""")
rep("""  const by = lcBooths(eid); const u = { formal: 0, f: {} }, l = { formal: 0, f: {} }; let n = 0;
  for (const bid of bids) { const o = by.get(bid); if (!o) continue; const ps = partyShares(eid, bid); if (!ps.formal) continue; n++;
    u.formal += o.formal; for (const [q, v] of Object.entries(o.f)) u.f[q] = (u.f[q] || 0) + v;""",
"""  const by = lcBooths(eid); const u = { formal: 0, f: {}, c: {} }, l = { formal: 0, f: {}, c: {} }; let n = 0;
  for (const bid of bids) { const o = by.get(bid); if (!o) continue; const ps = partyShares(eid, bid); if (!ps.formal) continue; n++;
    u.formal += o.formal; for (const [q, v] of Object.entries(o.f)) u.f[q] = (u.f[q] || 0) + v; for (const [k, v] of Object.entries(o.c || {})) u.c[k] = (u.c[k] || 0) + v;
    for (const r of (idx.sharesByBooth.get(eid + '|' + bid) || [])) l.c[r.party] = (l.c[r.party] || 0) + r.votes;""")
rep("""  const us = (q) => (L.u.f[q] || 0) / L.u.formal, ls = (q) => (L.l.f[q] || 0) / L.l.formal;""",
"""  const sub = subOn() && state.metric !== 'lclead' ? state.sub : null; const nm = sub ? subName(sub) : PARTY_NAME[p];
  const us = (q) => ((sub ? L.u.c[sub] : L.u.f[q]) || 0) / L.u.formal, ls = (q) => ((sub ? L.l.c[sub] : L.l.f[q]) || 0) / L.l.formal;""")
rep("""  if (state.metric === 'lc') return { v: us(p), label: `${PARTY_NAME[p]} upper house`, text: `${pct(us(p))} (lower house ${pct(ls(p))})` };
  const d = us(p) - ls(p); return { v: d, label: `${PARTY_NAME[p]}, upper minus lower`,""",
"""  if (state.metric === 'lc') return { v: us(p), label: `${nm} upper house`, text: `${pct(us(p))} (lower house ${pct(ls(p))})` };
  const d = us(p) - ls(p); return { v: d, label: `${nm}, upper minus lower`,""")

# 3. the first-preference share layer, booth and electorate
rep("""  if (state.metric === 'share') return { v: ps[p] ? ps[p].share : 0, label: `${PARTY_NAME[p]} primary`, text: pct(ps[p] ? ps[p].share : 0) };""",
"""  if (state.metric === 'share' && subOn()) { const v = subShareBooth(eid, bid, state.sub); return { v: v == null ? null : v, label: `${subName(state.sub)} primary`, text: v == null ? '–' : pct(v) }; }
  if (state.metric === 'share') return { v: ps[p] ? ps[p].share : 0, label: `${PARTY_NAME[p]} primary`, text: pct(ps[p] ? ps[p].share : 0) };""")
rep("""  if (state.metric === 'lc' || state.metric === 'lcgap' || state.metric === 'lclead') return lcMetric(eid, D.booths.filter(b => b.election_id === eid && b.contest_id === cid && b.booth_type === 'ordinary').map(b => b.booth_id), 'electorate');""",
"""  if (state.metric === 'lc' || state.metric === 'lcgap' || state.metric === 'lclead') return lcMetric(eid, D.booths.filter(b => b.election_id === eid && b.contest_id === cid && b.booth_type === 'ordinary').map(b => b.booth_id), 'electorate');
  if (state.metric === 'share' && subOn()) { const v = subShareContest(eid, cid, state.sub); return { v: v == null ? null : v, label: `${subName(state.sub)} primary`, text: v == null ? '–' : pct(v) }; }""")

# 4. legends name the party
rep("""    legend = legendRamp(`${PARTY_NAME[state.party]} ${state.metric === 'tcp' ? 'two-candidate preferred'""",
    """    legend = legendRamp(`${subOn() && (state.metric === 'share' || state.metric === 'lc') ? subName(state.sub) : PARTY_NAME[state.party]} ${state.metric === 'tcp' ? 'two-candidate preferred'""")
rep("""    legend = legendRamp(`${PARTY_NAME[state.party]}: upper house minus lower house`""",
    """    legend = legendRamp(`${subOn() ? subName(state.sub) : PARTY_NAME[state.party]}: upper house minus lower house`""")

# 5. the drop-down itself, under the party buttons; refreshed whenever the map redraws
rep("""          <div class="partybtns" id="party-btns" role="group" aria-label="Party to show"></div>""",
"""          <div class="partybtns" id="party-btns" role="group" aria-label="Party to show"></div>
          <select id="sel-sub" hidden aria-label="Which other party" style="margin-top:6px;width:100%"></select>""")
rep("""  if (state.metric === 'senate') await ensureSenate();
  if (state.metric === 'lc' || state.metric === 'lcgap' || state.metric === 'lclead') await ensureLcBooths(state.election);""",
"""  if (state.metric === 'senate') await ensureSenate();
  if (state.metric === 'lc' || state.metric === 'lcgap' || state.metric === 'lclead') await ensureLcBooths(state.election);
  if (state.party === 'OTH' && ['lc', 'lcgap'].includes(state.metric)) await Promise.all([ensureLcx(), ensureLc()]);
  syncSub();""")
rep("""    el('sel-party').addEventListener('change', (e) => { state.party = e.target.value; renderMap(); });""",
"""    el('sel-party').addEventListener('change', (e) => { state.party = e.target.value; renderMap(); });
    el('sel-sub').addEventListener('change', (e) => { state.sub = e.target.value; renderMap(); });""")
# the drop-down follows the party and layer choice straight away, not only once the map redraws
rep("""el('sel-party').addEventListener('change', (e) => { state.party = e.target.value; renderMap(); });""",
    """el('sel-party').addEventListener('change', async (e) => { state.party = e.target.value; if (state.party === 'OTH' && ['lc', 'lcgap'].includes(state.metric)) await Promise.all([ensureLcx(), ensureLc()]); syncSub(); renderMap(); });""")
rep("""el('sel-metric').addEventListener('change', async (e) => { state.metric = e.target.value;""",
    """el('sel-metric').addEventListener('change', async (e) => { state.metric = e.target.value; if (state.party === 'OTH' && ['lc', 'lcgap'].includes(state.metric)) await Promise.all([ensureLcx(), ensureLc()]); syncSub();""")

open(p, 'w', encoding='utf-8').write(s)
print('patched', p, n0, '->', len(s))
