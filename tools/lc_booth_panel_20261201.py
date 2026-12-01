"""Site patch (1 Dec): a booth's side panel speaks upper house when the map does. With an upper-house layer on, clicking a
booth now opens with 'Upper house at this booth' (the counted upper-house vote by party, against the lower house at the same
booth) and its region's projected five, with a button to its region's projected count. The lower-house figures follow as before.
Usage: python3 tools/lc_booth_panel_20261201.py site/index.html
"""
import sys
p = sys.argv[1]; s = open(p).read()
assert 'function lcBoothBlock(' not in s, 'already applied'
def rep(old, new, count=1):
    global s
    assert s.count(old) == count, (old[:100], s.count(old))
    s = s.replace(old, new)
BLOCK = r'''
// a booth's upper-house figures, for its side panel when an upper-house layer is on
function lcBoothBlock(eid, bid) {
  if (!(typeof curHouse === 'function' && curHouse() === 'lc')) return null;
  const by = lcBooths(eid), o = by && by.get(bid); if (!o || !o.formal) return null;
  const ps = partyShares(eid, bid), FAMS = ['COAL', 'ALP', 'GRN', 'ONP', 'VSP', 'OTH'];
  const lo = (f) => { if (!ps || !ps.formal) return null; let v = 0; for (const q of PARTIES) if (ps[q] && (q === f || (f === 'OTH' && q === 'IND'))) v += ps[q].votes; return v / ps.formal; };
  const rows = FAMS.filter(f => o.f[f]).sort((a, b) => o.f[b] - o.f[a]);
  const box = h('div', { class: 'lcbooth' }, h('h3', {}, 'Upper house at this booth'),
    h('div', { class: 'lcb-rows' }, ...rows.map(f => { const u = o.f[f] / o.formal, l = lo(f);
      return h('div', { class: 'lcb-row', title: `${pct(u)} upper house${l != null ? `, ${pct(l)} lower house` : ''}` }, h('span', { class: 'lcb-n' }, h('i', { style: `background:${partyColor(f)}` }), PARTY_NAME[f] === 'Other' ? 'Others' : PARTY_NAME[f]),
        h('div', { class: 'bar' }, h('b', { style: `width:${Math.min(100, 100 * u / 0.6).toFixed(1)}%;background:${partyColor(f)}` }), l != null ? h('i', { class: 'lcb-lo', style: `left:${Math.min(100, 100 * l / 0.6).toFixed(1)}%` }) : ''),
        h('span', { class: 'lcb-v' }, pct(u), l != null ? h('small', {}, ` lower ${pct(l, 0)}`) : '')); })),
    h('div', { class: 'hint' }, `${fmt(o.formal)} upper-house votes counted here, above and below the line. The tick and the small figure: the lower house at the same booth.`));
  const rid = o.rid, reg = rid && LCX.regions && LCX.regions[rid];
  if (reg && eid === LIVE.election && LCPROJ.j && LCPROJ.j.regions[rid]) { const sq = lcFiveSquares(rid, 16);
    box.append(h('div', { class: 'lcbooth-reg' }, h('div', {}, h('strong', {}, `${reg.name} Region`), h('span', { class: 'hint' }, ': our projected five')), sq || '',
      h('button', { type: 'button', class: 'btn seatlink', onclick: () => { setUnit('lc'); selectRegion(eid, rid, true); } }, 'Its projected count, step by step →'))); }
  return box;
}
'''
rep('function renderDetail(eid, bid) {', BLOCK.strip('\n') + '\nfunction renderDetail(eid, bid) {')
rep("  // candidate table\n  const fp = D.fp.filter(f => f.election_id === eid && f.booth_id === bid);",
    "  { const lb = lcBoothBlock(eid, bid); if (lb) root.append(lb); }\n  // candidate table\n  const fp = D.fp.filter(f => f.election_id === eid && f.booth_id === bid);")
rep(".lcdetail-proj { margin: 6px 0 14px;", ".lcbooth { margin: 6px 0 12px; padding-bottom: 10px; border-bottom: 1px solid var(--line); }\n.lcb-rows { display: flex; flex-direction: column; gap: 5px; margin: 4px 0 6px; } .lcb-row { display: grid; grid-template-columns: 92px 1fr 118px; gap: 8px; align-items: center; font-size: 13px; }\n.lcb-n { display: flex; align-items: center; gap: 6px; white-space: nowrap; overflow: hidden; } .lcb-n i { width: 9px; height: 9px; border-radius: 50%; flex: none; }\n.lcb-row .bar { position: relative; height: 10px; margin: 0; } .lcb-row .bar b { display: block; height: 100%; border-radius: 3px; } .lcb-lo { position: absolute; top: -3px; bottom: -3px; width: 2px; background: var(--fg); }\n.lcb-v { white-space: nowrap; font-weight: 700; text-align: right; font-variant-numeric: tabular-nums; } .lcb-v small { font-weight: 400; color: var(--fg-3); }\n.lcbooth-reg { display: flex; flex-direction: column; gap: 8px; margin-top: 10px; }\n.lcbooth-reg .btn { align-self: flex-start; }\n.lcdetail-proj { margin: 6px 0 14px;")
open(p, 'w').write(s); print('ok')
