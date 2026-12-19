"""Site: the upper house's real count, step by step, from the VEC's distribution of preferences (site/data/live/lc_official.json,
built by tools/lc_official_cbc.py). Declared regions get "The count, step by step" in the same viewer the projection used;
partial exclusions (a candidate out, their group still in) and surpluses are shown as moves, not a group leaving.
Earlier elections (2006-2022, site/data/lc_cbc.json.gz) are drawn the same way as 2026, with their own count.
Backup: site/_xfer/index_pre_lcofficial_20261219.html. Run from the project root."""
import shutil, sys
P = 'site/index.html'
s = open(P, encoding='utf-8').read()
if 'const LCOFF' in s:
    sys.exit('already applied')
shutil.copy(P, 'site/_xfer/index_pre_lcofficial_20261219.html')
E = []

# 1. the official count's loader, beside the projection's
E.append(("const LCPROJ = { j: null, at: null, loading: null };\n",
"""const LCPROJ = { j: null, at: null, loading: null };
// ---- the upper house's real count (site/data/live/lc_official.json, from tools/lc_official_cbc.py), once regions are declared
const LCOFF = { j: null, at: null };
async function pollLcOff() {
  try { const r = await fetch(`${DATA}live/lc_official.json?t=${Date.now()}`, { cache: 'no-store' }); if (!r.ok) return false;
    const j = await r.json(); if (!j || !j.regions) return false; const ch = j.generated !== LCOFF.at; LCOFF.j = j; LCOFF.at = j.generated; return ch; } catch (e) { return false; }
}
// ---- every earlier upper-house count, 2006-2022 (site/data/lc_cbc.json.gz, from tools/lc_official_cbc.py past): {election: {region: count}}
const LCCBC = { j: null, loading: null };
function ensureLcCbc() { if (LCCBC.j) return Promise.resolve(LCCBC.j); if (!LCCBC.loading) LCCBC.loading = loadGz('lc_cbc').then(j => (LCCBC.j = j || {})).catch(() => (LCCBC.j = {})); return LCCBC.loading; }
const lcYear = (eid) => { const e = idx.electionById && idx.electionById.get(eid); return e ? shortName(e).replace(/\\D+/g, '') : String(eid).replace(/\\D+/g, ''); };
function lcPrevEid(eid, cid) {   // the upper-house election before this one for the region, if we hold it
  const es = LC.contests.filter(x => x.contest_id === cid).map(x => x.election_id).filter(e => idx.electionById.get(e)).sort((a, b) => idx.electionById.get(a).date.localeCompare(idx.electionById.get(b).date));
  const i = es.indexOf(eid); return i > 0 ? es[i - 1] : null;
}
// an earlier election's region result in lcLive's shape, so it draws exactly like 2026
function lcPastL(eid, cid) {
  const c = LC.contestBy && LC.contestBy.get(eid + '|' + cid); if (!c) return null;
  const qv = c.quota || Math.floor(c.formal / 6) + 1;
  const groups = (LC.groupsBy.get(eid + '|' + cid) || []).map(g => { const ug = !g.grp || g.grp === 'UG';
    return { letter: ug ? '' : g.grp, name: g.party_name ? niceParty(g.party_name) : ug ? 'Ungrouped' : `Group ${g.grp}`, party: g.party, votes: g.total, atl: g.atl, btl: g.btl, fam: grpParty(g.party), q: g.total / qv }; })
    .sort((a, b) => b.votes - a.votes);
  const sh = {}; for (const g of groups) sh[g.fam] = (sh[g.fam] || 0) + g.votes / c.formal;
  const members = (LC.resultBy.get(eid + '|' + cid) || []).slice().sort((a, b) => a.order_elected - b.order_elected)
    .map(m => ({ order: m.order_elected, name: m.name, party_name: niceParty(m.party_name || m.party), g: { fam: grpParty(m.party) } }));
  return { r: { name: c.contest_name, formal: c.formal, informal: c.informal }, groups, sh, qv, declared: true, members, past: eid, pctEnrol: null };
}
"""))
E.append(("    const changed = j.fetched_at !== LIVE.lcAt; LIVE.lc = j; LIVE.lcAt = j.fetched_at; lcPruneProj(); return changed;",
          "    const changed = j.fetched_at !== LIVE.lcAt; LIVE.lc = j; LIVE.lcAt = j.fetched_at; lcPruneProj();\n"
          "    const off = Object.values(j.regions).some(r => r.declared) && !LCOFF.j ? await pollLcOff() : false; return changed || off;"))

# 2. the stepper reads the official count where there is one
E.append(("function lcStepper(rid, autoplay) {\n  const j = LCPROJ.j, R = j && j.regions[rid], B = R && R.base; if (!B || !B.snaps || B.snaps.length < 2) return null;",
          "function lcStepper(rid, autoplay, eid) {   // eid: an earlier election's real count (LCCBC); otherwise 2026's real count where declared, else the projection\n"
          "  const PAST = !!(eid && eid !== LIVE.election), OFF = PAST || !!(LCOFF.j && LCOFF.j.regions[rid]), j = PAST ? null : OFF ? LCOFF.j : LCPROJ.j;\n"
          "  const R = PAST ? { base: LCCBC.j && LCCBC.j[eid] && LCCBC.j[eid][rid] } : j && j.regions[rid], B = R && R.base; if (!B || !B.snaps || B.snaps.length < 2) return null;"))
E.append(("  const nm = (k) => { const g = lcpGroup(rid, k); if (g && g.fam === 'COAL') { const n = lcpName(rid, k); return n.length <= 12 ? n : 'Coalition'; } return lcpShort(rid, k); }, col = (k) => lcpColor(rid, k);",
          "  const G = PAST ? (B.groups || {}) : null, gnm = (k) => { const g = G[k] || {}; if (g.ungrouped) return g.name; return PARTY_NAME[g.party] && g.party !== 'OTH' && g.party !== 'IND' ? PARTY_NAME[g.party] : niceParty(g.name || ('Group ' + k)); };\n"
          "  const nm = (k) => { if (G) return gnm(k); const g = lcpGroup(rid, k); if (g && g.fam === 'COAL') { const n = lcpName(rid, k); return n.length <= 12 ? n : 'Coalition'; } return lcpShort(rid, k); }, col = (k) => G ? partyColor(grpParty((G[k] || {}).party || 'OTH')) : lcpColor(rid, k);"))
E.append(("title: on ? `Seat ${n + 1}: ${lcpCand(rid, s0.k, snaps[s0.i].el.filter(x => x === s0.k).length - 1) || nm(s0.k)} (${lcpName(rid, s0.k)}), step ${s0.i}`",
          "title: on ? `Seat ${n + 1}: ${(OFF ? (ELS[n] || [])[3] : lcpCand(rid, s0.k, snaps[s0.i].el.filter(x => x === s0.k).length - 1)) || nm(s0.k)} (${PAST ? nm(s0.k) : lcpName(rid, s0.k)}), step ${s0.i}`"))
E.append(("  const qs = (v) => v == null ? '' : v.toFixed(2);\n",
"""  const qs = (v) => v == null ? '' : v.toFixed(2);
  const ELS = steps.filter(s => s[0] === 'quota' || s[0] === 'fill');
  const cr = (s) => s[4] === s[5] ? `Count ${s[4]}` : `Counts ${s[4]}–${s[5]}`;
  const offCaption = (i, act, k, q, P, S) => { const s = steps[i - 1], who = `${s[3]} (${nm(k)})`;
    if (act === 'quota') return `${cr(s)}: ${who} reaches a quota: seat ${S.el.length} of 5.`;
    if (act === 'fill') return `${cr(s)}: ${who} is elected to seat ${S.el.length} of 5 short of a full quota, with no one left who could pass them.`;
    const gain = order.filter(x => x !== k && S.q[x] != null && (S.q[x] - (P.q[x] || 0)) > 0.0005).map(x => [x, S.q[x] - (P.q[x] || 0)]).sort((a, b) => b[1] - a[1]);
    const exh = Math.max(0, S.ex - P.ex), moved = gain.reduce((a, [, v]) => a + v, 0) + exh, stay = Math.max(0, q - moved);
    const amt = (v) => v >= 0.1 ? `${qs(v)} quotas` : `${fmt(Math.round(v * QV))} votes`;
    const parts = gain.filter(([, v]) => v / q >= 0.005).slice(0, 3).map(([x, v]) => `${pct(v / q, 0)} to ${nm(x)}`); if (stay / q >= 0.02) parts.unshift(`${pct(stay / q, 0)} stay with ${nm(k)}`); if (exh / q >= 0.02) parts.push(`${pct(exh / q, 0)} exhaust`);
    return `${cr(s)}: ` + (act === 'surplus' ? `${who} passes on a surplus of ${amt(q)}` : `${who} is excluded with ${amt(q)}`) + (parts.length && q > 0 ? `: ${parts.join(', ')}.` : '.'); };
"""))
E.append(("    const [act, k, q] = steps[i - 1], was = snaps[i - 1].el.filter(x => x === k).length, P = snaps[i - 1], S = snaps[i];\n",
          "    const [act, k, q] = steps[i - 1], was = snaps[i - 1].el.filter(x => x === k).length, P = snaps[i - 1], S = snaps[i];\n"
          "    if (OFF) return offCaption(i, act, k, q, P, S);\n"))

# 3. bars: a group leaves only when none of its candidates are left; surpluses and partial exclusions are moves
E.append(("isOut = act && act[0] === 'exclude' && act[1] === k;", "isOut = act && act[0] === 'exclude' && act[1] === k && v == null;"))
E.append(("add = P && act[0] === 'exclude' && !isOut && v != null && pv != null ? Math.max(0, v - pv) : 0;",
          "add = P && (act[0] === 'exclude' || act[0] === 'surplus') && act[1] !== k && v != null && pv != null ? Math.max(0, v - pv) : 0;"))
E.append(("background:${act && act[0] === 'exclude' ? col(act[1]) : 'transparent'}", "background:${act && (act[0] === 'exclude' || act[0] === 'surplus') ? col(act[1]) : 'transparent'}"))
E.append(("    if (act[0] === 'exclude') { const r = rows.get(act[1]); if (r) r.classList.add('leaving');",
          "    if (act[0] === 'exclude' || act[0] === 'surplus') { const r = rows.get(act[1]); if (r && S.q[act[1]] == null) r.classList.add('leaving');"))
E.append(("if (act[0] === 'exclude' && k === act[1]) { const v = a0 * (1 - e);", "if (act[0] === 'exclude' && k === act[1] && a1 == null) { const v = a0 * (1 - e);"))
E.append(("if (act[0] !== 'exclude' && k === act[1]) { const v = a0 + ((a1 == null ? 0 : a1) - a0) * e;", "if (k === act[1]) { const v = a0 + ((a1 == null ? 0 : a1) - a0) * e;"))

# 4. the "where preferences went" table: surpluses too; votes staying with the group shown in its colour
E.append(("        const gain = act === 'exclude' ? order.filter(", "        const gain = (act === 'exclude' || act === 'surplus') ? order.filter("))
E.append(("        const exh = act === 'exclude' ? S.ex - P.ex : 0, moved = gain.reduce((a, [, v]) => a + v, 0) + exh;",
          "        const exh = (act === 'exclude' || act === 'surplus') ? Math.max(0, S.ex - P.ex) : 0, stay = OFF && (act === 'exclude' || act === 'surplus') ? Math.max(0, q - gain.reduce((a, [, v]) => a + v, 0) - exh) : 0;\n"
          "        if (stay > 0.0005) gain.unshift([k, stay]); const moved = gain.reduce((a, [, v]) => a + v, 0) + exh;"))
E.append(("h('div', { class: 'hint' }, act === 'quota' ? 'reaches a quota: elected' : act === 'fill' ? 'takes the last seat' : 'excluded')),",
          "h('div', { class: 'hint' }, (OFF ? `${steps[i][3]} · ${cr(steps[i])} · ` : '') + (act === 'quota' ? 'reaches a quota: elected' : act === 'fill' ? (OFF ? 'elected without a full quota' : 'takes the last seat') : act === 'surplus' ? 'surplus passed on' : 'excluded'))),"))
E.append(("h('span', { class: 'hint' }, act === 'exclude' ? '–' : 'surplus stays with the group')",
          "h('span', { class: 'hint' }, act === 'exclude' ? '–' : OFF ? '' : 'surplus stays with the group')"))
E.append(("h('summary', {}, h('span', {}, 'Where preferences went (projected)'), h('span', { class: 'hint' }, ` · ${N} steps`)),",
          "h('summary', {}, h('span', {}, OFF ? 'Where preferences went' : 'Where preferences went (projected)'), h('span', { class: 'hint' }, ` · ${N} steps` + (OFF ? ` from ${B.counts} VEC counts` : ''))),"))
E.append(("h('p', { class: 'hint', style: 'margin-top:6px' }, 'Our projected count (the middle scenario), in quotas.",
          "h('p', { class: 'hint', style: 'margin-top:6px' }, OFF ? 'The VEC\\'s count, in quotas: each group\\'s line is the votes held by its candidates still in the count. Each line is a quota. One step for each candidate elected, excluded or passing on a surplus; the VEC runs each transfer as several counts, one per transfer value, and the step says which. Striped: votes that arrived at that step. Source: the VEC\\'s distribution of preferences.' : 'Our projected count (the middle scenario), in quotas."))

# 5. where it shows: the region's result (region page, region detail), and the map's region panel
E.append(("function lcLiveNodes(cid) {   // tonight's count for one region: progress, quota strip, groups, against 2022\n  const L = lcLive(cid); if (!L) return []; const r = L.r, p22 = LC.loaded ? lcShares('vic2022', cid) : null, out = [];",
          "function lcLiveNodes(cid, noSteps, eid) {   // one region's count or result (eid: an earlier election, drawn the same way): elected, quota strip, the count step by step, groups, against the election before\n"
          "  const L = eid && eid !== LIVE.election ? lcPastL(eid, cid) : lcLive(cid); if (!L) return []; const r = L.r, prevE = L.past ? lcPrevEid(L.past, cid) : 'vic2022', p22 = LC.loaded && prevE ? lcShares(prevE, cid) : null, out = [];"))
E.append(("  out.push(h('div', { class: 'hint' }, L.declared ? `${fmt(r.formal)} formal",
          "  if (L.declared && !noSteps && L.past) { const slot = h('div'); out.push(slot); ensureLcCbc().then(() => { const st = lcStepper(cid, false, L.past), B = LCCBC.j[L.past] && LCCBC.j[L.past][cid];\n"
          "    if (st) slot.replaceChildren(h('h3', {}, 'The count, step by step'), h('div', { class: 'hint' }, `The VEC's distribution of preferences: ${fmt(B.counts)} counts. Press Play to watch the five seats fill.`), ...st.nodes); }); }\n"
          "  else if (L.declared && !noSteps) { const st = lcStepper(cid); if (st) out.push(h('h3', {}, 'The count, step by step'), h('div', { class: 'hint' }, `The VEC's distribution of preferences: ${fmt(LCOFF.j.regions[cid].base.counts)} counts. Press Play to watch the five seats fill.`), ...st.nodes); }\n"
          "  out.push(h('div', { class: 'hint' }, L.declared ? `${fmt(r.formal)} formal"))
E.append(("if (p22) out.push(h('h3', {}, 'Against 2022'),", "if (p22) out.push(h('h3', {}, `Against ${lcYear(prevE)}`),"))
E.append(("h('td', {}, L.declared ? '2026' : '2026 so far')", "h('td', {}, L.past ? lcYear(L.past) : L.declared ? '2026' : '2026 so far')"))
E.append(("h('td', {}, '2022 final')", "h('td', {}, `${lcYear(prevE)} final`)"))
E.append(("h('p', { class: 'hint', style: 'margin-top:6px' }, OFF ? 'The VEC\\'s count, in quotas:",
          "h('p', { class: 'hint', style: 'margin-top:6px' }, OFF ? (PAST ? 'Group voting tickets: before 2026, a vote above the line followed its group\\'s registered ticket, so most preferences went where the parties sent them. ' : '') + 'The VEC\\'s count, in quotas:"))
E.append(("  const st = LCPROJ.j ? lcStepper(rid) : null;", "  const st = LCPROJ.j || LCOFF.j ? lcStepper(rid) : null, off = !!(LCOFF.j && LCOFF.j.regions[rid]);"))
E.append(("h('h4', {}, 'Our projected count, step by step'), h('div', { class: 'hint', style: 'margin:-2px 0 6px' }, `${lcpWhen()}. Press Play to watch the five seats fill.`)",
          "h('h4', {}, off ? 'The count, step by step' : 'Our projected count, step by step'), h('div', { class: 'hint', style: 'margin:-2px 0 6px' }, off ? 'The VEC\\'s distribution of preferences. Press Play to watch the five seats fill.' : `${lcpWhen()}. Press Play to watch the five seats fill.`)"))
E.append(("    ...lcLiveNodes(rid));\n  last.after(d);", "    ...lcLiveNodes(rid, !!st));\n  last.after(d);"))

for old, new in E:
    n = s.count(old)
    assert n == 1, (n, old[:90])
    s = s.replace(old, new, 1)
# 6. earlier elections drawn like 2026: the region detail (map) and the region page's past results
a = "  root.append(h('div', { class: 'hint' }, `${fmt(c.formal)} formal · ${fmt(c.informal)} informal (${pct(c.informal / (c.formal + c.informal))}) · ${c.vacancies} seats"
b = "  // flows: where the vote went on exclusion"
assert s.count(a) == 1 and s.count(b) == 1
i, j = s.index(a), s.index(b)
s = s[:i] + "  root.append(...lcLiveNodes(cid, false, eid));\n" + s[j:].replace("root.append(h('h3', {}, 'Where preferences went'), h('div', { class: 'hint', style: 'margin-bottom:6px' }, 'Vote value transferred", "root.append(h('h3', {}, 'Where preferences went, by party'), h('div', { class: 'hint', style: 'margin-bottom:6px' }, 'All transfers added up: vote value transferred", 1)
a = "  if (hist.length) { const x = hist[0];"
b = "  if (hist.length > 1) g3.append("
assert s.count(a) == 1 and s.count(b) == 1
i, j = s.index(a), s.index(b)
s = s[:i] + s[j:]
a = "  if (hist.length) {\n    const groups22"
b = "  // 4 electorates"
assert s.count(a) == 1 and s.count(b) == 1
i, j = s.index(a), s.index(b)
s = s[:i] + """  { const yrs = hist.filter(x => x.eid !== LIVE.election);
    if (yrs.length) { const box = h('div', { class: 'box', style: 'margin-top:14px' }), tabs = h('div', { class: 'cbc-tabs', style: 'flex-wrap:wrap;gap:6px;margin-bottom:8px' }), body = h('div');
      const pick = (eid) => { for (const b of tabs.children) b.classList.toggle('on', b.dataset.eid === eid); body.replaceChildren(...lcLiveNodes(rid, false, eid)); };
      for (const x of yrs) tabs.append(h('button', { type: 'button', class: 'cbc-tab', 'data-eid': x.eid, onclick: () => pick(x.eid) }, lcYear(x.eid)));
      box.append(h('h3', {}, 'Each election in full'), h('div', { class: 'hint', style: 'margin-bottom:8px' }, 'Pick a year: who was elected, each group\\'s first preferences, and the VEC\\'s count, step by step.'), tabs, body);
      s3.append(box); pick(yrs[0].eid); } }
""" + s[j:]

open(P, 'w', encoding='utf-8').write(s)
print(f'applied {len(E)} edits')
