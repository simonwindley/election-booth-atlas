"""Site patch (1 Dec): the upper house's Regions view gets the same tools as Booths and Electorates (Simon: 'Region view should
also have options to play with... that's the point of the house really').

Map, Upper house, Regions:
- Colour by works here too: Leader (count so far), Party upper-house share, Party upper minus lower house (same booths, added up
  across the region), and a new layer, Party upper-house seats (2026: expected seats on our projection; past elections: seats won).
- Each region carries its five seats as squares, in the spectrum's style: our projected five in the order elected, solid where
  likely (90%+), paler where leaning, hatched for a toss-up. Past elections keep their dots for the members elected.
- Hover: group names shortened so long ones no longer break the row; the party layers add their figure; the projected five.
- Click: the side panel links to the region page, has Add to my atlas, and shows the projected five before the count so far.
Region pages and the Dashboard's Council table get Add to my atlas too; My atlas counts seats and regions.
Usage: python3 tools/lc_regions_view_20261201.py site/index.html
"""
import sys
p = sys.argv[1]; s = open(p).read()
assert 'function lcRegionVal(' not in s, 'already applied'
def rep(old, new, count=1):
    global s
    assert s.count(old) == count, (old[:100], s.count(old))
    s = s.replace(old, new)

# --- the menu: a seats layer; Colour by stays visible in Regions; party picker for the party layers
rep('              <option value="lcgap">Party upper house minus lower house, same booths</option>\n',
    '              <option value="lcgap">Party upper house minus lower house, same booths</option>\n              <option value="lcseats">Party upper-house seats, by region</option>\n')
rep("const LC_METRICS = ['lclead', 'lc', 'lcgap'];", "const LC_METRICS = ['lclead', 'lc', 'lcgap', 'lcseats'];")
rep("function partyOff() { return state.unit === 'lc' || NOPARTY_METRICS.includes(state.metric); }",
    "function partyOff() { return (state.unit === 'lc' && !['lc', 'lcgap', 'lcseats'].includes(state.metric)) || NOPARTY_METRICS.includes(state.metric); }")
rep("el('sel-metric').parentElement.hidden = u === 'lc';", "el('sel-metric').parentElement.hidden = u === 'lc' && !houseOn();")
rep("u === 'lc' ? 'Legislative Council regions: five members each, elected by proportional representation. Dots are the members elected, in the order the count filled the seats; the fill is the party with the largest share of the region vote.'",
    "u === 'lc' ? 'Legislative Council regions: five members each, elected by proportional representation. Each region\\'s five seats sit on the map (2026: our projection; past elections: the members elected, in order). Colour by any of the upper-house layers.'")
rep("  lcgap: 'The chosen party\\'s upper-house share minus its lower-house share, from the same voters at the same booths: where people split their vote.',",
    "  lcgap: 'The chosen party\\'s upper-house share minus its lower-house share, from the same voters at the same booths: where people split their vote.',\n  lcseats: 'The chosen party\\'s upper-house seats in each region: in 2026, the seats it can expect on our projection (its chances added up); in past elections, the seats it won.',")
# a seats layer only makes sense by region: switch there
rep("  if (state.unit === 'lc') return renderLcMap();\n  clearLcMarkers();",
    "  if (state.metric === 'lcseats' && state.unit !== 'lc' && houseOn()) { setUnit('lc'); return; }\n  if (state.unit === 'lc') return renderLcMap();\n  clearLcMarkers();")

rep("const t = METRIC_HINT[k] || ''; const box = el('metric-hint');", "const t0 = METRIC_HINT[k] || '', t = state.unit === 'lc' ? t0.replace(/ at each booth/g, ' in each region').replace(/, from the VEC's count by voting centre/, '').replace(/ by voting centre/, '') : t0; const box = el('metric-hint');")
rep("el('f-census').hidden = u === 'lc' || state.metric !== 'census';", "el('f-census').hidden = u === 'lc' || state.metric !== 'census'; try { metricHint(); const em = el('detail').querySelector(':scope > .empty'); if (em) em.textContent = u === 'lc' ? 'Click a region for its count so far, our projection of its five seats, and a link to the region page.' : 'Click a booth to see its results and how the same venue has voted across elections, or switch to Electorates and click a seat for the full result.'; } catch (e) { }")
# --- region values for each layer
HELP = r'''
// ---- Regions view (upper house): one value per region for the chosen layer, and its five seats as squares
function lcRegionBooths(eid, cid) { const reg = LCX.regions && LCX.regions[cid]; if (!reg) return []; const ds = new Set(reg.districts); return D.booths.filter(b => b.election_id === eid && b.booth_type === 'ordinary' && ds.has(b.contest_id)).map(b => b.booth_id); }
function lcRegionVal(eid, cid, have) {
  const m = state.metric, p = state.party, sub = subOn() ? state.sub : null;
  const live = !have && eid === LIVE.election ? lcLive(cid) : null;
  if (m === 'lc') {
    if (live) { const v = sub ? live.groups.filter(g => g.party === sub).reduce((a, g) => a + (g.votes || 0), 0) / live.r.formal : (live.sh[p] || 0); return { v, text: pct(v) }; }
    if (have) { if (sub) { const rows = LC.groupsBy.get(eid + '|' + cid) || []; const t = rows.reduce((a, r) => a + r.total, 0); const v = t ? rows.filter(r => r.party === sub).reduce((a, r) => a + r.total, 0) / t : null; return { v, text: v == null ? '–' : pct(v) }; }
      const sh = lcShares(eid, cid); const v = sh.formal ? ((sh[p] || {}).share || 0) : null; return { v, text: v == null ? '–' : pct(v) }; }
    return { v: null };
  }
  if (m === 'lcgap') {
    if (!lcBoothsOn() || !(live || have)) return { v: null };
    const L = lcAt(eid, lcRegionBooths(eid, cid)); if (!L || !L.u.formal || !L.l.formal) return { v: null };
    const us = ((sub ? L.u.c[sub] : L.u.f[p]) || 0) / L.u.formal, ls = ((sub ? L.l.c[sub] : L.l.f[p]) || 0) / L.l.formal, d = us - ls;
    return { v: d, text: `${d >= 0 ? '+' : '−'}${(100 * Math.abs(d)).toFixed(1)} pts (upper ${pct(us)}, lower ${pct(ls)}, ${fmt(L.n)} booths)` };
  }
  if (m === 'lcseats') {
    if (live) { const R = LCPROJ.j && LCPROJ.j.regions[cid]; if (!R || !R.base) return { v: null };
      let e = 0; for (const [k, ch] of Object.entries(R.chance)) { const g = lcpGroup(cid, k); if ((g ? g.fam : 'OTH') === p) e += ch.reduce((a, c) => a + c, 0); }
      const n = lcpFive(cid).filter(x => { const g = lcpGroup(cid, x.k); return (g ? g.fam : 'OTH') === p; }).length;
      return { v: e, text: `${n} on our projection (expected ${e.toFixed(1)})` }; }
    if (have) { const res = LC.resultBy.get(eid + '|' + cid) || []; const n = res.filter(r => grpParty(r.party) === p || (p === 'COAL' && ['LIB', 'NAT'].includes(r.party))).length; return { v: n, text: `${n} won` }; }
    return { v: null };
  }
  // leader (default)
  if (live) { let best = null; for (const q of PARTIES) if (live.sh[q] && (!best || live.sh[q] > live.sh[best])) best = q; return { cat: best, strength: best ? live.sh[best] : 0 }; }
  if (have) { const sh = lcShares(eid, cid); let best = null; for (const q of PARTIES) if (sh[q] && (!best || sh[q].share > sh[best].share)) best = q; return { cat: best, strength: best ? sh[best].share : 0 }; }
  return { cat: null };
}
function lcFiveSquares(rid, size) {   // the projected five as squares: solid likely, pale leaning, hatched toss-up
  const five = lcpFive(rid); if (!five.length) return null; const z = size || 13;
  const box = h('div', { class: 'lc5', style: `display:flex;gap:3px;align-items:center` });
  for (const s of five) { const c = lcpColor(rid, s.k), t = lcpTier(s.ch);
    const bg = t === 'likely' ? c : t === 'lean' ? mix(c, '#FFFFFF', 0.45) : `repeating-linear-gradient(135deg, ${c} 0 3px, ${mix(c, '#FFFFFF', 0.7)} 3px 6px)`;
    box.append(h('i', { style: `display:block;width:${z}px;height:${z}px;border-radius:3px;background:${bg}`, title: `${s.who || lcpName(rid, s.k)} (${lcpName(rid, s.k)}): ${Math.round(100 * s.ch)}%` })); }
  return box;
}
'''
rep('async function renderLcMap() {', HELP.strip('\n') + '\nasync function renderLcMap() {')

# renderLcMap: colour by the chosen layer, squares for 2026
rep("""  const have = LC.contests.some(c => c.election_id === eid);
  for (const f of fc.features) {
    const cid = f.properties.contest_id; let color = 'rgba(0,0,0,0)';
    if (!have && eid === LIVE.election) { const L = lcLive(cid); if (L) { let best = null; for (const p of PARTIES) if (L.sh[p] && (!best || L.sh[p] > L.sh[best])) best = p; if (best) { const t = Math.max(0, Math.min(1, (L.sh[best] - 0.25) / 0.3)); color = mix(css('--map-bg'), partyColor(best), 0.35 + 0.45 * t); } } }
    if (have) { const sh = lcShares(eid, cid); let best = null; for (const p of PARTIES) if (sh[p] && (!best || sh[p].share > sh[best].share)) best = p; if (best) { const t = Math.max(0, Math.min(1, (sh[best].share - 0.25) / 0.3)); color = mix(css('--map-bg'), partyColor(best), 0.35 + 0.45 * t); } }
    map.setFeatureState({ source: 'contests', id: cid }, { color, fresh: false });""",
"""  const have = LC.contests.some(c => c.election_id === eid);
  const lm = ['lc', 'lcgap', 'lcseats'].includes(state.metric) && houseOn() ? state.metric : 'lclead', live26 = !have && eid === LIVE.election;
  try { await ensureLcx(); } catch (e) { }
  if (lm === 'lcgap') await ensureLcBooths(eid);
  if (live26 && !LCPROJ.j) ensureLcProj().then(() => { if (state.unit === 'lc' && state.election === eid && mapReady) renderMap(); });
  const RV = new Map(fc.features.map(f => [f.properties.contest_id, lcRegionVal(eid, f.properties.contest_id, have)]));
  const vs = [...RV.values()].map(x => x.v).filter(v => v != null);
  const smax = Math.max(0.05, ...vs), glim = Math.max(0.02, ...vs.map(Math.abs)), pcol = partyColor(state.party);
  clearLcMarkers();   // again: another redraw may have added its markers while this one waited
  for (const f of fc.features) {
    const cid = f.properties.contest_id; let color = 'rgba(0,0,0,0)'; const x = RV.get(cid);
    if (lm === 'lclead') { if (x.cat) { const t = Math.max(0, Math.min(1, (x.strength - 0.25) / 0.3)); color = mix(css('--map-bg'), partyColor(x.cat), 0.35 + 0.45 * t); } }
    else if (x.v != null) color = lm === 'lc' ? seqColor(state.party, x.v, smax) : lm === 'lcgap' ? divColor(state.party, x.v, glim) : (x.v < 0.05 ? mix(css('--map-bg'), pcol, 0.06) : mix(css('--map-bg'), pcol, 0.2 + 0.8 * Math.min(1, x.v / 3)));
    map.setFeatureState({ source: 'contests', id: cid }, { color, fresh: false });
    if (live26 && LCPROJ.j) { const sq = lcFiveSquares(cid, 13); if (sq) { const box = h('div', { style: 'width:max-content;padding:4px 5px;background:var(--surface);border:1px solid var(--line);border-radius:8px;box-shadow:0 1px 3px rgba(0,0,0,.2);cursor:pointer' }, sq);
      box.addEventListener('click', () => selectRegion(eid, cid)); const mk = new maplibregl.Marker({ element: box, anchor: 'center' }).setLngLat(labelPoint(f)).addTo(map); LC.markers.push(mk); } }""")
# legends for the party layers (replace the whole legend block's start)
rep("""  legend.append(h('h4', {}, have ? 'Legislative Council: members elected' : 'Legislative Council regions'));""",
"""  const pnm = subOn() ? subName(state.sub) : PARTY_NAME[state.party], when = live26 ? `Counted to ${LIVE.lc ? fmtTime(LIVE.lc.fetched_at) : 'now'}.` : '';
  const sqNote = live26 ? ' Squares: our projected five in each region, in the order elected; solid likely (90%+), paler leaning, hatched a toss-up. Click a region for its count and projection.' : have ? ' Dots: the members elected, in order.' : '';
  if (lm !== 'lclead') {
    const lg = lm === 'lc' ? legendRamp(`${pnm}: upper-house primary vote, by region`, [mix(css('--map-bg'), pcol, 0.12), pcol], ['0%', pct(smax, 0)], `Above and below the line together. ${when}${sqNote}`, null)
      : lm === 'lcgap' ? legendRamp(`${pnm}: upper house minus lower house, by region`, [NEG(), css('--surface-2'), pcol], [pts(-glim, 0) + ' pts', '0', pts(glim, 0) + ' pts'], `${lcBoothsOn() ? 'The same voters at the same election-day booths, added up across each region\\'s electorates. ' + when : 'No upper-house booth figures for this election (2010 on, and the 2026 count).'}${sqNote}`, null)
      : legendRamp(`${PARTY_NAME[state.party]}: upper-house seats, by region`, [mix(css('--map-bg'), pcol, 0.06), pcol], ['0', '3 seats'], `${live26 ? 'Seats the party can expect on our projection: its chances of a first, second and third seat added up. Hover for the projected count.' : 'Seats won.'}${sqNote}`, null);
    setLegend(lg); map.setFilter('contest-sel', ['==', 'contest_id', selected && selected.region && selected.election === eid ? selected.region : '']); el('map-loading').hidden = true; return;
  }
  legend.append(h('h4', {}, have ? 'Legislative Council: members elected' : 'Legislative Council regions'));""")
rep("""h('div', { class: 'hint', style: 'margin-top:6px' }, `Fill: the party with the largest share of the first preferences counted so far in the region (deeper = larger). Counted to ${fmtTime(LIVE.lc.fetched_at)}. Hover a region for its quotas; click for the count by group.`)); }""",
    """h('div', { class: 'hint', style: 'margin-top:6px' }, `Fill: the party with the largest share of the first preferences counted so far in the region (deeper = larger). Counted to ${fmtTime(LIVE.lc.fetched_at)}.${sqNote} Hover a region for its quotas.`)); }""")

# --- hover: short names, the layer's figure, the projected five
rep("""  if (Lv) { box.append(h('div', {}, h('strong', {}, Lv.r.name)), h('div', { class: 'k' }, `${Lv.pctEnrol != null ? Lv.pctEnrol + '% of enrolment counted' : ''} · ${Lv.bIn}/${Lv.bAll} booths`)); for (const g of Lv.groups.slice(0, 6)) box.append(h('div', { class: 'row' }, h('span', { class: 'chip' }, h('i', { style: `background:${partyColor(g.fam)}` }), g.name), h('b', {}, `${pct(g.votes / Lv.r.formal)} · ${g.q.toFixed(2)} q`))); return box; }""",
"""  if (Lv) { box.append(h('div', {}, h('strong', {}, Lv.r.name)), h('div', { class: 'k' }, `${Lv.pctEnrol != null ? Lv.pctEnrol + '% of enrolment counted' : ''} · ${Lv.bIn}/${Lv.bAll} booths`));
    if (['lc', 'lcgap', 'lcseats'].includes(state.metric)) { const x = lcRegionVal(eid, cid, false); if (x.v != null) box.append(h('div', { class: 'k', style: 'margin:2px 0 4px;color:var(--fg);font-weight:700' }, `${state.metric === 'lcseats' ? PARTY_NAME[state.party] : subOn() ? subName(state.sub) : PARTY_NAME[state.party]}: ${x.text}`)); }
    for (const g of Lv.groups.slice(0, 6)) box.append(h('div', { class: 'row' }, h('span', { class: 'chip', style: 'white-space:nowrap' }, h('i', { style: `background:${partyColor(g.fam)}` }), ({ COAL: 'Coalition', ALP: 'Labor', GRN: 'Greens', ONP: 'One Nation', VSP: 'Socialists' })[g.fam] || niceParty(g.name).replace(/ Victoria$/, '').replace(/^Affordable Housing Now – /, '').replace(/ Party$/, '')), h('b', { style: 'white-space:nowrap' }, `${pct(g.votes / Lv.r.formal)} · ${g.q.toFixed(2)} q`)));
    const sq = LCPROJ.j ? lcFiveSquares(cid, 12) : null; if (sq) box.append(h('div', { class: 'k', style: 'margin-top:6px' }, 'Our projection, in order elected:'), sq);
    return box; }""")

# --- side panel: link to the region page, Add to my atlas, the projected five
rep("""    root.append(h('h2', {}, lcLive(cid).r.name), h('div', { class: 'meta' }, `${e.name} · Legislative Council region · count in progress`), ...lcLiveNodes(cid));
    return;""",
"""    const nm = lcLive(cid).r.name;
    root.append(h('h2', {}, nm, ' ', watchBtn(cid, nm + ' Region')), h('div', { class: 'meta' }, `${e.name} · Legislative Council region · count in progress`),
      h('div', { style: 'margin:6px 0 10px' }, h('a', { class: 'btn seatlink', href: '#region/' + cid.replace(/^vicr-/, ''), title: `${nm} Region: the count, our projection step by step, who's standing and past results`, onclick: (ev) => { ev.preventDefault(); openRegion(cid); } }, `Go to the ${nm} Region page →`)));
    if (LCPROJ.j && LCPROJ.j.regions[cid]) { const five = lcpFive(cid), con = lcpContest(cid);
      root.append(h('h3', {}, 'Our projection'), h('div', { class: 'tablewrap' }, h('table', { class: 'data' }, h('tbody', {}, ...five.map((s, i) => h('tr', {}, h('td', { class: 'num', style: 'width:20px' }, i + 1), h('td', {}, h('span', { class: 'chip ' + lcpTier(s.ch) }, h('i', { style: `background:${lcpColor(cid, s.k)}` }), s.who || lcpName(cid, s.k))), h('td', { class: 'hint' }, lcpShort(cid, s.k)), h('td', { class: 'num' }, `${Math.round(100 * s.ch)}%`)))))),
        con.length ? h('div', { class: 'hint' }, 'In the running: ' + con.slice(0, 4).map(c => `${lcpShort(cid, c.k)}${c.n > 1 ? ` (${['', '', '2nd', '3rd', '4th'][c.n]} seat)` : ''} ${Math.round(100 * c.ch)}%`).join(', ')) : '',
        h('div', { class: 'hint' }, `${lcpWhen()}. The full count, step by step, on the region page.`), h('h3', {}, 'The count so far')); }
    else if (!LCPROJ.j) ensureLcProj().then(() => { if (selected && selected.region === cid) renderRegionDetail(eid, cid); });
    root.append(...lcLiveNodes(cid));
    return;""")

# --- region page and the Dashboard's Council table: Add to my atlas; My atlas counts both
rep("    h('h1', {}, reg.name + ' Region'),", "    h('h1', {}, reg.name + ' Region', watchBtn(rid, reg.name + ' Region', true)),")
rep("function updateWatchOpt() { const o = document.querySelector('#dash-status option[value=\"watching\"]'); if (o) o.textContent = `My atlas (${WATCH.size} ${WATCH.size === 1 ? 'seat' : 'seats'})`; }",
    "function updateWatchOpt() { const o = document.querySelector('#dash-status option[value=\"watching\"]'); if (!o) return; const r = [...WATCH].filter(c => String(c).startsWith('vicr-')).length, n = WATCH.size - r; o.textContent = `My atlas (${n} ${n === 1 ? 'seat' : 'seats'}${r ? `, ${r} ${r === 1 ? 'region' : 'regions'}` : ''})`; }")
rep("h('td', {}, h('a', { href: '#region/' + rid.replace(/^vicr-/, ''), onclick: (ev) => { ev.preventDefault(); openRegion(rid); } }, reg.name), h('div', { style: 'margin-top:6px' }, rbtn)),",
    "h('td', {}, h('div', { style: 'display:flex;align-items:center;gap:6px' }, watchBtn(rid, reg.name + ' Region'), h('a', { href: '#region/' + rid.replace(/^vicr-/, ''), onclick: (ev) => { ev.preventDefault(); openRegion(rid); } }, reg.name)), h('div', { style: 'margin-top:6px' }, rbtn)),")
open(p, 'w').write(s); print('ok')
