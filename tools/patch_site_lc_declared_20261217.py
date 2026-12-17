"""Site: show the declared upper house as facts (17 Dec 2026). Pairs with live/patch_lc_declared_20261217.py (the feed now carries
declared / elected_members per region). For a declared region the site shows the members elected, in order, and the final first
preferences; the projection (lc_proj.json) is dropped for that region everywhere (dashboard panel, map squares, region pages).
Usage: python3 tools/patch_site_lc_declared_20261217.py [site/index.html]   (backs up to site/_xfer/index_pre_lcdeclared_20261217.html)
"""
import sys, os, shutil
p = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'site', 'index.html')
s = open(p, encoding='utf-8').read()
if 'function lcDeclared(' in s:
    sys.exit('already patched: ' + p)
R = []
def rep(old, new, n=1):
    global s
    c = s.count(old)
    assert c == n, f'expected {n} of: {old[:90]!r}, found {c}'
    s = s.replace(old, new)
    R.append(old[:60])

# feed hooks: drop declared regions from the projection whenever either file loads
rep("LIVE.lc = j; LIVE.lcAt = j.fetched_at; return changed;", "LIVE.lc = j; LIVE.lcAt = j.fetched_at; lcPruneProj(); return changed;")
rep("LCPROJ.j = j; LCPROJ.at = j.generated; return ch;", "LCPROJ.j = j; LCPROJ.at = j.generated; lcPruneProj(); return ch;")

# lcLive: declared + members (each with its group)
rep("  return { r, groups, sh, qv, bIn: ord.filter(b => b.reported).length, bAll: ord.length, early, pctEnrol: r.counted ? r.counted.pct_enrolment : null };",
    "  const declared = !!(r.declared && r.elected_members && r.elected_members.length);\n"
    "  const members = declared ? r.elected_members.slice().sort((a, b) => a.order - b.order).map(m => { const g = groups.find(x => x.group_id === m.group_id); return { ...m, g: g || { fam: lcParty(m.party_name), name: m.party_name, q: 0, group_id: m.group_id } }; }) : [];\n"
    "  return { r, groups, sh, qv, bIn: ord.filter(b => b.reported).length, bAll: ord.length, early, pctEnrol: r.counted ? r.counted.pct_enrolment : null, declared, members };")
rep("const LC_FAM = ['ONP', 'COAL', 'ALP', 'GRN'];",
    "const LC_FAM = ['ONP', 'COAL', 'ALP', 'GRN'];\n"
    "// declared regions (VEC 'Elected members'): facts replace the projection\n"
    "const LC_ORD = ['1st', '2nd', '3rd', '4th', '5th'];\n"
    "function lcDeclared(rid) { const r = LIVE.lc && LIVE.lc.regions && LIVE.lc.regions[rid]; return !!(r && r.declared && r.elected_members && r.elected_members.length); }\n"
    "function lcAllDeclared() { const R = LIVE.lc && LIVE.lc.regions; const ks = R ? Object.keys(R) : []; return ks.length > 0 && ks.every(lcDeclared); }\n"
    "function lcPruneProj() { if (!LCPROJ.j || !LCPROJ.j.regions || !LIVE.lc) return; for (const rid of Object.keys(LCPROJ.j.regions)) if (lcDeclared(rid)) delete LCPROJ.j.regions[rid]; }\n"
    "function lcMemberName(m) { const [sn, gv] = String(m.name || '').split(','); return `${(gv || '').trim()} ${lcpTitle((sn || '').trim())}`.trim(); }")

# seats on cards and the Council strip: the members elected
rep("function lcSeatsSoFar(L) {\n", "function lcSeatsSoFar(L) {\n  if (L.declared) return { full: L.members.map(m => m.g), part: [], open: 0 };\n")
rep("      ...seats.full.map(g => h('i', { style: `background:${partyColor(g.fam)}`, title: `${who(g)} (${g.name}): a full quota on first preferences (${g.q.toFixed(2)} quotas)` })),",
    "      ...seats.full.map((g, i) => h('i', { style: `background:${partyColor(g.fam)}`, title: L.declared ? `${lcMemberName(L.members[i])} (${L.members[i].party_name}): elected ${LC_ORD[i]}` : `${who(g)} (${g.name}): a full quota on first preferences (${g.q.toFixed(2)} quotas)` })),")
rep("h('div', { class: 'sub' }, `${L.pctEnrol != null ? L.pctEnrol + '% counted' : ''} · ${L.bIn}/${L.bAll} booths`)",
    "h('div', { class: 'sub' }, L.declared ? 'Declared' : `${L.pctEnrol != null ? L.pctEnrol + '% counted' : ''} · ${L.bIn}/${L.bAll} booths`)")
rep("h('div', { class: 'lcdq', style: 'margin:0 0 2px' }, 'Upper house, 5 seats (first-preference quotas):')",
    "h('div', { class: 'lcdq', style: 'margin:0 0 2px' }, L.declared ? 'Upper house, 5 seats (elected):' : 'Upper house, 5 seats (first-preference quotas):')")
rep("function lcSeatPlan(rid, L) {\n",
    "function lcSeatPlan(rid, L) {\n  if (L.declared) return { full: L.members.map((m, i) => ({ g: m.g, who: lcMemberName(m), nth: i, elected: true })), open: 0, contenders: [] };\n")
rep("h('div', { class: 'k' }, `${niceParty(it.s.g.name).replace(/ Victoria$/, '')}, ${it.region} · ${['1st', '2nd', '3rd', '4th', '5th'][it.s.nth] || ''} on the ticket`), h('div', { class: 'k' }, `a full quota on first preferences (${it.s.g.q.toFixed(2)} quotas for the group)`)",
    "h('div', { class: 'k' }, it.s.elected ? `${niceParty(it.s.g.name).replace(/ Victoria$/, '')}, ${it.region} · elected ${LC_ORD[it.s.nth] || ''}` : `${niceParty(it.s.g.name).replace(/ Victoria$/, '')}, ${it.region} · ${['1st', '2nd', '3rd', '4th', '5th'][it.s.nth] || ''} on the ticket`), it.s.elected ? '' : h('div', { class: 'k' }, `a full quota on first preferences (${it.s.g.q.toFixed(2)} quotas for the group)`)")
rep("h('span', { class: 'lbl' }, 'Full quotas so far:')", "h('span', { class: 'lbl' }, lcAllDeclared() ? 'Elected:' : 'Full quotas so far:')")
rep("h('p', { class: 'hint', style: 'margin:4px 0 0' }, 'The 40 Council seats read off",
    "h('p', { class: 'hint', style: 'margin:4px 0 0' }, lcAllDeclared() ? 'The 40 members elected, by party, as declared by the VEC. Hover a seat for who; click it for the region.' : 'The 40 Council seats read off")
rep("return h('div', { class: 'panel' }, h('h3', {}, 'The upper-house count so far'),",
    "return h('div', { class: 'panel' }, h('h3', {}, lcAllDeclared() ? 'The upper house: elected' : 'The upper-house count so far'),")
rep("h('div', { class: 'hint' }, `First preferences counted in all ${rows.length} regions",
    "h('div', { class: 'hint' }, lcAllDeclared() ? 'All eight regions declared by the VEC. First preferences: the final count. Change: against the same region in 2022.' : `First preferences counted in all ${rows.length} regions")
rep("h('p', { class: 'hint', style: 'margin:-6px 0 12px' }, 'Two houses on each card.",
    "h('p', { class: 'hint', style: 'margin:-6px 0 12px' }, lcAllDeclared() ? 'Two houses on each card. Map: the region\\'s electorates, each shaded by who won it in the lower house. Dots: the region\\'s five members elected, in order.' : 'Two houses on each card.")
rep("h('p', { class: 'hint', style: 'margin-top:8px' }, 'Five seats per region.",
    "h('p', { class: 'hint', style: 'margin-top:8px' }, lcAllDeclared() ? 'Five seats per region. A quota is one sixth of the formal vote, plus one; the strip is each group\\'s first-preference vote measured in quotas, with a line at every quota. Click a region for its result.' : 'Five seats per region.")
rep("box.append(lcRegionCards(live), h('p', { class: 'hint', style: 'margin:-6px 0 0' }, 'The count so far. Map:",
    "box.append(lcRegionCards(live), h('p', { class: 'hint', style: 'margin:-6px 0 0' }, lcAllDeclared() ? 'Map: each electorate shaded by who won it in the lower house. Dots: the region\\'s five members elected, in order. Click a region for its result.' : 'The count so far. Map:")

# the map: members elected as dots, the legend notes; seats metric counts members
rep("when = live26 ? `Counted to ${LIVE.lc ? fmtTime(LIVE.lc.fetched_at) : 'now'}.` : '';",
    "when = live26 ? (lcAllDeclared() ? 'Declared by the VEC.' : `Counted to ${LIVE.lc ? fmtTime(LIVE.lc.fetched_at) : 'now'}.`) : '';")
rep("const sqNote = live26 ? ' Squares:", "const sqNote = live26 && lcAllDeclared() ? ' Dots: the members elected, in order.' : live26 ? ' Squares:")
rep("    // elected members as a row of dots at the region's label point\n",
    "    { const Ld = live26 && lcDeclared(cid) ? lcLive(cid) : null;   // 2026, declared: the members elected\n"
    "      if (Ld) { const box = h('div', { style: 'display:flex;width:max-content;gap:3px;padding:3px 4px;background:var(--surface);border:1px solid var(--line);border-radius:12px;box-shadow:0 1px 3px rgba(0,0,0,.2);cursor:pointer' });\n"
    "        Ld.members.forEach((m, i) => box.append(h('i', { style: `display:block;width:12px;height:12px;border-radius:50%;background:${partyColor(m.g.fam)};border:1.5px solid var(--surface)`, title: `${lcMemberName(m)} (${m.party_name}), elected ${LC_ORD[i]}` })));\n"
    "        box.addEventListener('click', () => selectRegion(eid, cid));\n"
    "        const mk = new maplibregl.Marker({ element: box, anchor: 'center' }).setLngLat(labelPoint(f)).addTo(map); LC.markers.push(mk); } }\n"
    "    // elected members as a row of dots at the region's label point\n")
rep("    if (live) { const R = LCPROJ.j && LCPROJ.j.regions[cid]; if (!R || !R.base) return { v: null };",
    "    if (live && live.declared) { const n = live.members.filter(m => m.g.fam === p).length; return { v: n, text: `${n} won` }; }\n"
    "    if (live) { const R = LCPROJ.j && LCPROJ.j.regions[cid]; if (!R || !R.base) return { v: null };")

# region detail and region page: the result
rep("  out.push(h('div', { class: 'hint' }, `${fmt(r.formal)} formal · ${fmt(r.informal)} informal (${pct(r.informal / (r.formal + r.informal))}) · ${L.pctEnrol != null ? L.pctEnrol + '% of enrolment' : ''} · ${L.bIn} of",
    "  if (L.declared) out.push(h('h3', {}, 'Elected, in order'), h('div', { class: 'tablewrap' }, h('table', { class: 'data' }, h('tbody', {}, ...L.members.map((m, i) => h('tr', {}, h('td', { class: 'num', style: 'width:24px' }, i + 1),\n"
    "    h('td', {}, h('span', { class: 'chip' }, h('i', { style: `background:${partyColor(m.g.fam)}` }), lcMemberName(m))), h('td', { class: 'hint' }, m.party_name)))))));\n"
    "  out.push(h('div', { class: 'hint' }, L.declared ? `${fmt(r.formal)} formal · ${fmt(r.informal)} informal (${pct(r.informal / (r.formal + r.informal))}) · ${L.pctEnrol != null ? L.pctEnrol + '% of enrolment · ' : ''}quota ${fmt(L.qv)}. Declared by the VEC.` : `${fmt(r.formal)} formal · ${fmt(r.informal)} informal (${pct(r.informal / (r.formal + r.informal))}) · ${L.pctEnrol != null ? L.pctEnrol + '% of enrolment' : ''} · ${L.bIn} of")
rep("h('div', { class: 'hint' }, 'Each group\\'s first preferences in quotas, with a line at every quota. Five seats;",
    "h('div', { class: 'hint' }, L.declared ? 'Each group\\'s first preferences in quotas, with a line at every quota.' : 'Each group\\'s first preferences in quotas, with a line at every quota. Five seats;")
rep("g.votes ? pct(g.atl / g.votes, 0) : '–'", "g.votes && g.atl != null ? pct(g.atl / g.votes, 0) : '–'")
rep("h('td', {}, '2026 so far')", "h('td', {}, L.declared ? '2026' : '2026 so far')")
rep("· Legislative Council region · count in progress`", "· Legislative Council region · ${lcLive(cid).declared ? 'declared' : 'count in progress'}`")
rep("[['count', 'The count']]", "[['count', lcDeclared(rid) ? 'The result' : 'The count']]")
rep("h('h2', {}, 'The count so far'), ...liveLc)", "h('h2', {}, lcDeclared(rid) ? 'The result' : 'The count so far'), ...liveLc)")

bakdir = os.path.join(os.path.dirname(os.path.abspath(p)), '_xfer'); os.makedirs(bakdir, exist_ok=True)
bak = os.path.join(bakdir, 'index_pre_lcdeclared_20261217.html')
if not os.path.exists(bak):
    shutil.copy2(p, bak)
open(p, 'w', encoding='utf-8').write(s)
print(f'patched {p}: {len(R)} edits | backup {bak}')
