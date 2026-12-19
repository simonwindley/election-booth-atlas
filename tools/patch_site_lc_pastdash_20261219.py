"""Site: the Dashboard's upper house for earlier elections (2006-2022) drawn exactly like 2026 - the headline shares with
change on the election before, the Elected tally, the 40-seat strip, the region cards (that year's lower-house electorates,
shaded by who won them, inside that year's region; the five elected as dots) opening to the full result and the VEC's
count step by step, and the region table. Also tidies 2026's declared region panel ('the result', no 'quotas so far'
seat list) and drops the stale 'Council as elected in 2022' block once 2026 is declared.
Needs patch_site_lc_official_20261219.py applied first. Backup: site/_xfer/index_pre_lcpastdash_20261219.html.
Run from the project root."""
import shutil, sys
P = 'site/index.html'
s = open(P, encoding='utf-8').read()
if 'function pastShapes' in s:
    sys.exit('already applied')
if 'const LCCBC' not in s:
    sys.exit('apply patch_site_lc_official_20261219.py first')
shutil.copy(P, 'site/_xfer/index_pre_lcpastdash_20261219.html')
E = []

# 1. an earlier election's shapes: its lower-house electorates, each placed in its upper-house region
E.append(("function regionShape(rid, fill) {",
"""// an earlier election's electorates and regions for the region cards (the boundary sets in force that year)
const PAST_SHP = {}, LC_SHP_SETS = { vic2006: ['2001', '2005'], vic2010: ['2001', '2005'], vic2014: ['2013', '2013'], vic2018: ['2013', '2013'], vic2022: ['2022', '2022'] };
function pastShapes(eid) {
  if (PAST_SHP[eid]) return PAST_SHP[eid]; const st = LC_SHP_SETS[eid]; if (!st) return Promise.resolve(null);
  return (PAST_SHP[eid] = Promise.all([loadGz('boundary_vic_la_' + st[0], 'geojson'), loadGz('boundary_vic_lc_' + st[1], 'geojson')]).then(([la, lc]) => {
    const parts = (g) => g.type === 'Polygon' ? [g.coordinates] : g.coordinates;
    const rings = la.features.map(f => ({ cid: f.properties.contest_id, polys: parts(f.geometry).map(p => { const r = p[0], k = Math.max(1, Math.floor(r.length / 160)); return r.filter((_, i) => i % k === 0); }) }));
    const inside = (pt, rs) => rs.some(r => { let c = false; for (let i = 0, j = r.length - 1; i < r.length; j = i++) { const [xi, yi] = r[i], [xj, yj] = r[j]; if ((yi > pt[1]) !== (yj > pt[1]) && pt[0] < (xj - xi) * (pt[1] - yi) / (yj - yi) + xi) c = !c; } return c; });
    const regs = {}; for (const f of lc.features) regs[f.properties.contest_id] = { name: f.properties.name, outer: parts(f.geometry).map(p => p[0]), districts: [] };
    for (const r of rings) {   // each electorate to the region holding most of its outline's points
      const pts = r.polys.flat(), tally = {}; for (let i = 0; i < pts.length; i += Math.max(1, Math.floor(pts.length / 40))) for (const [rid, g] of Object.entries(regs)) if (inside(pts[i], g.outer)) { tally[rid] = (tally[rid] || 0) + 1; break; }
      const best = Object.entries(tally).sort((a, b) => b[1] - a[1])[0]; if (best) regs[best[0]].districts.push(r.cid); }
    return { rings, regs };
  }).catch(() => null));
}
const lcOpen = (rid) => { if (LCX.regions && LCX.regions[rid]) openRegion(rid); };   // regions that no longer exist have no page
function regionShape(rid, fill) {"""))
E.append(("function regionShape(rid, fill) {   // fill: a colour, or a function cid -> colour for each electorate\n  const reg = LCX.regions[rid]; if (!LOC || !reg) return '';",
          "function regionShape(rid, fill, P) {   // fill: a colour, or a function cid -> colour for each electorate; P: an earlier election's shapes (pastShapes)\n"
          "  const reg = P ? P.regs[rid] : LCX.regions[rid], RINGS = P ? P.rings : LOC && LOC.rings; if (!RINGS || !reg) return '';"))

# 2. an earlier election's members carry their group (quotas, name) like 2026's
E.append(("g: { fam: grpParty(m.party) } }));", "g: groups.find(x => x.letter && x.letter === m.grp) || { fam: grpParty(m.party), name: m.party_name || m.party, q: 0 } }));"))

# 3. the 40-seat strip
E.append(("function lcCouncilStrip(rows) {", "function lcCouncilStrip(rows, allDec = lcAllDeclared()) {"))
E.append(("h('span', { class: 'lbl' }, lcAllDeclared() ? 'Elected:'", "h('span', { class: 'lbl' }, allDec ? 'Elected:'"))
E.append(("h('p', { class: 'hint', style: 'margin:4px 0 0' }, lcAllDeclared() ?", "h('p', { class: 'hint', style: 'margin:4px 0 0' }, allDec ?"))

# 4. the region cards
E.append(("function lcRegionCards(rows) {", "function lcRegionCards(rows, eid) {\n  const PASTE = !!(eid && eid !== LIVE.election);"))
E.append(("la = new Map(dashRows(LIVE.election).map(r => [r.cid, r]));", "la = new Map(dashRows(PASTE ? eid : LIVE.election).map(r => [r.cid, r]));"))
E.append(("onclick: () => toggleLcDetail(grid, card, x.rid, dots),", "onclick: () => toggleLcDetail(grid, card, x.rid, dots, eid),"))
E.append(("  locatorSvg([]).then(() => { for (const [el2, rid, fill] of shapes) el2.innerHTML = regionShape(rid, fill); }).catch(() => {});\n  return grid;",
          "  (PASTE ? pastShapes(eid) : locatorSvg([]).then(() => null)).then((Ps) => { for (const [el2, rid, fill] of shapes) el2.innerHTML = regionShape(rid, fill, Ps || undefined); }).catch(() => {});\n  return grid;"))

# 5. a card's panel: earlier elections; 2026 declared says 'the result' and drops the 'quotas so far' seat list
E.append(("function toggleLcDetail(grid, card, rid, dots) {", "function toggleLcDetail(grid, card, rid, dots, eid) {\n  const PASTE = !!(eid && eid !== LIVE.election);"))
E.append(("  const L = lcLive(rid); if (!L) return;\n  const seats", "  const L = PASTE ? lcPastL(eid, rid) : lcLive(rid); if (!L) return;\n  const seats"))
E.append(("  const st = LCPROJ.j || LCOFF.j ? lcStepper(rid) : null, off = !!(LCOFF.j && LCOFF.j.regions[rid]);",
          "  const st = PASTE ? lcStepper(rid, false, eid) : LCPROJ.j || LCOFF.j ? lcStepper(rid) : null, off = PASTE || !!(LCOFF.j && LCOFF.j.regions[rid]);"))
E.append(("h('span', { class: 'hint' }, 'the count so far'), h('button', { type: 'button', class: 'map-btn', onclick: () => openRegion(rid) }, 'Region page →'),",
          "h('span', { class: 'hint' }, L.declared ? (PASTE ? `the ${lcYear(eid)} result` : 'the result') : 'the count so far'), LCX.regions && LCX.regions[rid] ? h('button', { type: 'button', class: 'map-btn', onclick: () => openRegion(rid) }, 'Region page →') : '',"))
E.append(("onclick: () => toggleLcDetail(grid, card, rid) }, '✕')", "onclick: () => toggleLcDetail(grid, card, rid, null, eid) }, '✕')"))
E.append(("    seats.length ? h('div', { class: 'lcseatlist' }", "    seats.length && !L.declared ? h('div', { class: 'lcseatlist' }"))
E.append(("    ...lcLiveNodes(rid, !!st));\n  last.after(d);", "    ...lcLiveNodes(rid, !!st, eid));\n  last.after(d);"))

# 6. the panel itself
E.append(("function lcLivePanel() {\n  const regions = Object.entries(LCX.regions).sort((a, b) => a[1].name.localeCompare(b[1].name));\n"
          "  const rows = regions.map(([rid, reg]) => ({ rid, reg, L: lcLive(rid), p22: LC.loaded ? lcShares('vic2022', rid) : null })).filter(x => x.L);\n  if (!rows.length) return null;\n",
"""function lcLivePanel(eid) {   // the upper house at a glance; eid: an earlier election, drawn the same way as 2026
  const PASTE = !!(eid && eid !== LIVE.election);
  const regions = (PASTE ? LC.contests.filter(c => c.election_id === eid).map(c => [c.contest_id, { name: c.contest_name }]) : Object.entries(LCX.regions)).sort((a, b) => a[1].name.localeCompare(b[1].name));
  const rows = regions.map(([rid, reg]) => { const pe = PASTE ? lcPrevEid(eid, rid) : 'vic2022'; return { rid, reg, L: PASTE ? lcPastL(eid, rid) : lcLive(rid), p22: LC.loaded && pe ? lcShares(pe, rid) : null }; }).filter(x => x.L);
  if (!rows.length) return null;
  const allDec = PASTE || lcAllDeclared(), prevYr = PASTE ? (PREV[eid] && rows.some(x => x.p22) ? lcYear(PREV[eid]) : null) : '2022';
  const FAMS = LC_FAM.filter(f => rows.some(x => (x.L.sh[f] || 0) > 0));
"""))

for old, new in E:
    n = s.count(old)
    assert n == 1, (n, old[:100])
    s = s.replace(old, new, 1)

def in_fn(name, end_marker, pairs):
    """replacements inside one function's text only"""
    global s
    i = s.index(name); j = s.index(end_marker, i)
    body = s[i:j]
    for old, new, cnt in pairs:
        n = body.count(old)
        assert n == cnt or (cnt is None and n >= 1), (name, n, old[:80])
        body = body.replace(old, new)
    s = s[:i] + body + s[j:]

in_fn('function regionShape(rid, fill, P)', '\n}\n', [('LOC.rings', 'RINGS', None), ('LOC && RINGS', 'LOC && LOC.rings', 1)])
in_fn('function lcCouncilStrip(rows, allDec', '\nfunction lcLivePanel', [('onclick: () => openRegion(it.rid) });', 'onclick: () => lcOpen(it.rid) });', 1),
    ("  const counts = h('div', { class: 'strip-counts' }",
     "  const othN = {}; for (const it of items) if (it.fam === 'OTH' && it.s) { const n = niceParty(it.s.g.name || '').replace(/^Pauline Hanson's /, '').replace(/ Vic(toria)?$/, ''); othN[n] = (othN[n] || 0) + 1; }   // who the crossbench were\n"
     "  const othList = Object.entries(othN).sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0])).map(([n, c]) => `${n} ${c}`).join(', ');\n"
     "  const counts = h('div', { class: 'strip-counts' }", 1),
    ("h('b', {}, tally[f]))),", "h('b', {}, tally[f]), f === 'OTH' && othList ? h('small', { class: 'hint' }, ` (${othList})`) : '')),", 1)])
in_fn('function lcLivePanel(eid)', '\nasync function renderDashLc', [
    ('LC_FAM', 'FAMS', None),
    ('const FAMS = FAMS.filter', 'const FAMS = LC_FAM.filter', 1),
    ('lcAllDeclared()', 'allDec', None),
    ('const allDec = PASTE || allDec', 'const allDec = PASTE || lcAllDeclared()', 1),
    ("LIVE.lc.fetched_at ? fmtTime(LIVE.lc.fetched_at) : ''", "!PASTE && LIVE.lc && LIVE.lc.fetched_at ? fmtTime(LIVE.lc.fetched_at) : ''", 1),
    ("'All eight regions declared by the VEC. First preferences: the final count. Change: against the same region in 2022.'",
     "(PASTE ? `The ${lcYear(eid)} upper house, as declared by the VEC. First preferences: the final count.` : 'All eight regions declared by the VEC. First preferences: the final count.') + (prevYr ? ` Change: against the same${PASTE ? '-named' : ''} region in ${prevYr}.` : '')", 1),
    ("h('th', { class: 'num' }, 'Counted')", "h('th', { class: 'num' }, PASTE ? 'Formal votes' : 'Counted')", 1),
    ("h('td', { class: 'num' }, L.pctEnrol != null ? L.pctEnrol + '%' : '–', h('small', { class: 'hint', style: 'display:block;font-size:11px' }, `${L.bIn}/${L.bAll} booths`)),",
     "PASTE ? h('td', { class: 'num' }, fmt(L.r.formal)) : h('td', { class: 'num' }, L.pctEnrol != null ? L.pctEnrol + '%' : '–', h('small', { class: 'hint', style: 'display:block;font-size:11px' }, `${L.bIn}/${L.bAll} booths`)),", 1),
    ('lcCouncilStrip(rows)', 'lcCouncilStrip(rows, allDec)', 1),
    ('lcRegionCards(rows),', 'lcRegionCards(rows, eid),', 1),
    ('openRegion(x.rid)', 'lcOpen(x.rid)', None),
])

# 7. the Dashboard: earlier elections get the same panel; 2026 declared drops the stale 'as elected in 2022' block
E2 = [("eid === LIVE.election ? ensureLcProj().catch(() => null) : null]); }",
       "eid === LIVE.election ? ensureLcProj().catch(() => null) : null, eid !== LIVE.election ? ensureLcCbc().catch(() => null) : null]); }"),
      ("  if (eid === LIVE.election && LIVE.lc) { const pp = lcProjPanel(); if (pp) box.append(pp); const lp = lcLivePanel(); if (lp) box.append(lp); }",
       "  if (eid === LIVE.election && LIVE.lc) { const pp = lcProjPanel(); if (pp) box.append(pp); const lp = lcLivePanel(); if (lp) box.append(lp); if (lp && lcAllDeclared()) return; }\n"
       "  else if (LC.contests.some(c => c.election_id === eid)) { const lp = lcLivePanel(eid); if (lp) { box.append(lp); return; } }")]
for old, new in E2:
    n = s.count(old)
    assert n == 1, (n, old[:100])
    s = s.replace(old, new, 1)

open(P, 'w', encoding='utf-8').write(s)
print(f'applied {len(E) + len(E2)} edits plus the in-function replacements')
