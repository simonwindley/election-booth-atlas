"""Site patch (1 Dec): the upper-house projection on the dashboard and the region pages.

Reads site/data/live/lc_proj.json (written by analysis/lc2026/lcproj.py). Adds:
- dashboard (upper house): 'Our projection: the Council' panel above the count so far - a 40-seat strip from the
  projection (solid = likely, pale = leaning, hatched = toss-up), tallies with ranges, and a region table with the
  projected five and each region's last-seat contest;
- region page: a 'Projection' section - the projected five with chances, seat chances by party, first preferences
  counted v projected, votes still to come, the count stepper (the projected count step by step), upper v lower house,
  above v below the line.
Usage: python3 tools/lc_proj_ui_20261201.py site/index.html
"""
import sys, re
p = sys.argv[1]; s = open(p).read()
assert 'LCPROJ' not in s, 'already applied'

def rep(old, new, count=1):
    global s
    assert s.count(old) == count, (old[:80], s.count(old))
    s = s.replace(old, new)

CSS = r'''
.lcp-strip .box.lean { opacity: .55; }
.lcp-strip .box.toss { background-image: repeating-linear-gradient(45deg, rgba(255,255,255,.55) 0 3px, transparent 3px 7px) !important; opacity: .8; }
.lcp-tally { display: flex; flex-wrap: wrap; gap: 6px 14px; margin: 4px 0 8px; font-size: 14px; }
.lcp-tally b { font-size: 16px; }
.lcp-tally small { color: var(--fg-3); }
.lcp-five { display: flex; flex-wrap: wrap; gap: 4px 6px; }
.lcp-five .chip { white-space: nowrap; }
.lcp-five .chip.lean { opacity: .7; }
.lcp-five .chip.toss { opacity: .55; border-style: dashed; }
.lcp-ch { font-size: 12px; color: var(--fg-3); margin-left: 3px; }
.lcp-bars { display: grid; grid-template-columns: minmax(120px, 210px) 1fr 52px; gap: 3px 10px; align-items: center; font-size: 14px; }
.lcp-bars .bar { position: relative; height: 16px; background: var(--surface-2, #EEE9DF); border-radius: 4px; overflow: hidden; }
.lcp-bars .bar i { position: absolute; left: 0; top: 0; bottom: 0; display: block; }
.lcp-bars .bar i.now { opacity: .45; }
.lcp-bars .bar::after { content: ''; position: absolute; inset: 0; background: repeating-linear-gradient(90deg, transparent 0, transparent calc(100% / 3 - 1px), var(--surface) calc(100% / 3 - 1px), var(--surface) calc(100% / 3)); pointer-events: none; }
.lcp-bars .n { text-align: right; font-variant-numeric: tabular-nums; }
.lcp-bars .el { font-weight: 700; }
.lcp-bars .out { opacity: .45; text-decoration: line-through; }
.lcp-step { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; margin: 10px 0; }
.lcp-step button { height: 36px; min-width: 36px; border-radius: 8px; border: 1px solid var(--line); background: var(--surface); font-size: 16px; cursor: pointer; }
.lcp-step input[type=range] { flex: 1; min-width: 140px; }
.lcp-step .what { flex-basis: 100%; font-weight: 600; }
.lcp-ab { display: grid; grid-template-columns: minmax(120px, 210px) 1fr 46px; gap: 3px 10px; align-items: center; font-size: 14px; }
.lcp-ab .bar { display: flex; height: 14px; border-radius: 4px; overflow: hidden; background: var(--surface-2, #EEE9DF); }
.lcp-ab .bar i { display: block; height: 100%; }
@media (max-width: 640px) { .lcp-bars, .lcp-ab { grid-template-columns: minmax(90px, 130px) 1fr 44px; font-size: 13px; } }
'''
rep('</style>', CSS + '</style>')

JS = r'''
// ---- the upper-house projection (site/data/live/lc_proj.json, from analysis/lc2026/lcproj.py)
const LCPROJ = { j: null, at: null, loading: null };
async function pollLcProj() {
  try { const r = await fetch(`${DATA}live/lc_proj.json?t=${Date.now()}`, { cache: 'no-store' }); if (!r.ok) return false;
    const j = await r.json(); if (!j || !j.regions) return false; const ch = j.generated !== LCPROJ.at; LCPROJ.j = j; LCPROJ.at = j.generated; return ch; } catch (e) { return false; }
}
function ensureLcProj() { if (LCPROJ.j) return Promise.resolve(LCPROJ.j); if (!LCPROJ.loading) LCPROJ.loading = pollLcProj().then(() => LCPROJ.j); return LCPROJ.loading; }
const lcpTitle = (w) => String(w || '').toLowerCase().replace(/(^|[\s\-'’])(\p{L})/gu, (m, a, b) => a + b.toUpperCase()).replace(/\bMc(\p{L})/gu, (m, b) => 'Mc' + b.toUpperCase());
// a projection key (party code, or OTH:<letter>) -> the region's group in tonight's count
function lcpGroup(rid, k) {
  const r = LIVE.lc && LIVE.lc.regions && LIVE.lc.regions[rid]; if (!r) return null;
  const g = r.groups.find(g => (g.party !== 'OTH' ? g.party : 'OTH:' + (g.letter || g.name)) === k); return g ? { ...g, fam: lcParty(g.name) } : null;
}
function lcpName(rid, k) { const g = lcpGroup(rid, k); return g ? niceParty(g.name).replace(/ Victoria$/, '').replace(/^Affordable Housing Now – /, '') : k.replace(/^OTH:/, 'Group '); }
function lcpShort(rid, k) { const g = lcpGroup(rid, k); if (!g) return k; return { ALP: 'Labor', COAL: 'Coalition', GRN: 'Greens', ONP: 'One Nation', VSP: 'Socialists' }[g.fam] || lcpName(rid, k); }
function lcpColor(rid, k) { const g = lcpGroup(rid, k); return partyColor(g ? g.fam : 'OTH'); }
function lcpCand(rid, k, i) {   // the i-th candidate (0 = first) in that group's column
  const g = lcpGroup(rid, k); const noms = (LCX.noms && LCX.noms.regions[rid]) || []; const n = g && g.letter && noms.find(y => y.letter === g.letter);
  const c = n && n.candidates[i]; return c ? `${c.given} ${lcpTitle(c.surname)}` : null;
}
// the projected five, in the order elected, each with the chance its party wins at least that many seats
function lcpFive(rid) {
  const R = LCPROJ.j && LCPROJ.j.regions[rid]; if (!R || !R.base) return [];
  const seen = {}; return R.base.elected.map(k => { const n = seen[k] = (seen[k] || 0) + 1; const ch = (R.chance[k] || [])[n - 1]; return { k, n, ch: ch == null ? 1 : ch, who: lcpCand(rid, k, n - 1) }; });
}
const lcpTier = (ch) => ch >= 0.9 ? 'likely' : ch >= 0.6 ? 'lean' : 'toss';
// the region's undecided seats: groups whose next seat is between 5% and 95%
function lcpContest(rid) {
  const R = LCPROJ.j && LCPROJ.j.regions[rid]; if (!R) return [];
  const out = []; for (const [k, v] of Object.entries(R.chance)) v.forEach((c, i) => { if (c > 0.04 && c < 0.96) out.push({ k, n: i + 1, ch: c }); });
  return out.sort((a, b) => b.ch - a.ch);
}
function lcpWhen() { const j = LCPROJ.j; return j ? `Projection run ${fmtTime(j.generated)} on the count to ${fmtTime(j.lc_fetched)}` : ''; }
function lcProjPanel() {
  const j = LCPROJ.j; if (!j || !j.regions) return null;
  const regions = Object.entries(LCX.regions).sort((a, b) => a[1].name.localeCompare(b[1].name)).filter(([rid]) => j.regions[rid] && j.regions[rid].base);
  if (!regions.length) return null;
  const FAMO = ['ALP', 'GRN', 'VSP', 'OTH', 'ONP', 'COAL'];
  const items = [], tally = {}, lo = {}, hi = {};
  for (const [rid, reg] of regions) {
    for (const s of lcpFive(rid)) { const g = lcpGroup(rid, s.k), fam = g ? g.fam : 'OTH'; items.push({ ...s, rid, region: reg.name, fam, g }); tally[fam] = (tally[fam] || 0) + 1; }
    const R = j.regions[rid]; for (const [k, v] of Object.entries(R.chance)) { const g = lcpGroup(rid, k), fam = g ? g.fam : 'OTH'; lo[fam] = (lo[fam] || 0) + v.filter(c => c >= 0.9).length; hi[fam] = (hi[fam] || 0) + v.filter(c => c >= 0.1).length; }
  }
  items.sort((a, b) => FAMO.indexOf(a.fam) - FAMO.indexOf(b.fam) || (FAMO.indexOf(a.fam) < 3 ? b.ch - a.ch : a.ch - b.ch));
  const tip = h('div', { class: 'tip lcstrip-tip', hidden: true });
  const strip = h('div', { class: 'strip lcp-strip', role: 'img', 'aria-label': `Projected Council: ${FAMO.filter(f => tally[f]).map(f => `${PARTY_NAME[f] || 'Others'} ${tally[f]}`).join(', ')}` });
  const show = (it, ev) => { tip.innerHTML = '';
    tip.append(h('div', {}, h('strong', {}, it.who || lcpName(it.rid, it.k))), h('div', { class: 'k' }, `${lcpName(it.rid, it.k)}, ${it.region} · seat ${it.n} for the group`), h('div', { class: 'k' }, `Chance: ${Math.round(100 * it.ch)}%${it.ch < 0.9 ? ' · in the running too: ' + lcpContest(it.rid).filter(c => c.k !== it.k).slice(0, 3).map(c => `${lcpShort(it.rid, c.k)} ${Math.round(100 * c.ch)}%`).join(', ') : ''}`));
    tip.hidden = false; const pr = strip.parentElement.getBoundingClientRect(), r = ev.currentTarget.getBoundingClientRect();
    tip.style.left = Math.max(0, Math.min(pr.width - 300, r.left - pr.left - 120)) + 'px'; tip.style.top = (r.bottom - pr.top + 6) + 'px'; };
  for (const it of items) { const b = h('div', { class: 'box ' + lcpTier(it.ch), tabindex: '0', style: `background:${partyColor(it.fam)}`, 'aria-label': `${it.who || lcpName(it.rid, it.k)}, ${it.region}, ${Math.round(100 * it.ch)}%`, onclick: () => openRegion(it.rid) });
    b.addEventListener('mouseenter', (ev) => show(it, ev)); b.addEventListener('focus', (ev) => show(it, ev)); b.addEventListener('mouseleave', () => { tip.hidden = true; }); b.addEventListener('blur', () => { tip.hidden = true; }); strip.append(b); }
  if (items.length === 40) strip.append(h('div', { class: 'maj', style: `left:calc(${100 * 21 / 40}% - 1px)` }, h('span', { style: 'left:-24px' }, 'majority 21')));
  const fams = FAMO.filter(f => tally[f] || hi[f]).sort((a, b) => (tally[b] || 0) - (tally[a] || 0));
  const counts = h('div', { class: 'lcp-tally' }, ...fams.map(f => h('span', { class: 'chip' }, h('i', { style: `background:${partyColor(f)}` }), `${PARTY_NAME[f] === 'Other' ? 'Others' : PARTY_NAME[f]} `, h('b', {}, String(tally[f] || 0)), lo[f] !== hi[f] ? h('small', {}, ` (${lo[f] || 0}–${hi[f] || 0})`) : '')));
  const t = h('table', { class: 'data' }, h('thead', {}, h('tr', {}, h('th', {}, 'Region'), h('th', {}, 'Projected five, in order elected'), h('th', {}, 'The last seat'))));
  const tb = h('tbody'); t.append(tb);
  for (const [rid, reg] of regions) {
    const five = lcpFive(rid), con = lcpContest(rid);
    tb.append(h('tr', { class: 'clickable', onclick: () => openRegion(rid) }, h('td', {}, h('a', { href: '#region/' + rid.replace(/^vicr-/, ''), onclick: (ev) => { ev.preventDefault(); openRegion(rid); } }, reg.name)),
      h('td', {}, h('div', { class: 'lcp-five' }, ...five.map(s => h('span', { class: 'chip ' + lcpTier(s.ch), title: `${s.who || ''} (${lcpName(rid, s.k)}): ${Math.round(100 * s.ch)}%` }, h('i', { style: `background:${lcpColor(rid, s.k)}` }), lcpShort(rid, s.k))))),
      h('td', {}, (() => { const last = five.slice().sort((a, b) => a.ch - b.ch)[0]; const list = con.slice(); if (last && !list.some(c => c.k === last.k && c.n === last.n) && list.length) list.unshift({ k: last.k, n: last.n, ch: last.ch });
        return list.length ? list.sort((a, b) => b.ch - a.ch).slice(0, 3).map(c => `${lcpShort(rid, c.k)}${c.n > 1 ? ` (${['', '', '2nd', '3rd', '4th'][c.n]} seat)` : ''} ${Math.round(100 * c.ch)}%`).join(' v ') : h('span', { class: 'hint' }, 'all five likely'); })())));
  }
  return h('div', { class: 'panel' }, h('h3', {}, 'Our projection: the Council'),
    h('div', { class: 'hint' }, `Who we expect to fill the 40 seats once the preferences are counted, region by region. ${lcpWhen()}.`), counts,
    h('div', { class: 'strip-panel lcstrip', style: 'margin:6px 0 10px' }, strip, tip), h('p', { class: 'hint', style: 'margin:2px 0 10px' }, 'Solid: likely (90%+). Pale: leaning (60–90%). Hatched: a toss-up. Ranges: seats likely to seats with at least a 10% chance. Hover a seat for who; click for the region.'),
    h('div', { class: 'tablewrap' }, t),
    h('p', { class: 'hint', style: 'margin-top:8px' }, 'How: the count so far, plus the votes still to come (early, postal and absent votes, read from how they differ in the lower house in the same region), then a full count of five seats with real Senate ballots from the same region standing in for each party\'s voters, translated onto this ballot. Voters who copy their party\'s card follow its 2026 upper-house card; a few number straight across from column A. Chances come from re-running the count with the uncertain parts varied. An estimate, not a result: the VEC counts upper-house preferences over the next two weeks.'));
}
// region page: the projection section
function lcProjNodes(rid) {
  const j = LCPROJ.j, R = j && j.regions[rid]; if (!R || !R.base) return [];
  const B = R.base, five = lcpFive(rid), out = [];
  out.push(h('div', { class: 'hint' }, `${lcpWhen()}. Chances from ${R.runs} runs of the count.`));
  out.push(h('h3', {}, 'The projected five'), h('div', { class: 'tablewrap' }, h('table', { class: 'data' }, h('tbody', {}, ...five.map((s, i) => h('tr', {}, h('td', { class: 'num', style: 'width:24px' }, i + 1),
    h('td', {}, h('span', { class: 'chip ' + lcpTier(s.ch) }, h('i', { style: `background:${lcpColor(rid, s.k)}` }), s.who || lcpName(rid, s.k))), h('td', { class: 'hint' }, lcpName(rid, s.k)), h('td', { class: 'num' }, `${Math.round(100 * s.ch)}%`)))))));
  // chances by party
  const ch = Object.entries(R.chance).sort((a, b) => b[1].reduce((x, y) => x + y, 0) - a[1].reduce((x, y) => x + y, 0));
  out.push(h('h3', {}, 'Seat chances by group'), h('div', { class: 'tablewrap' }, h('table', { class: 'data' }, h('thead', {}, h('tr', {}, h('th', {}, 'Group'), h('th', { class: 'num' }, '1 seat+'), h('th', { class: 'num' }, '2+'), h('th', { class: 'num' }, '3+'))),
    h('tbody', {}, ...ch.map(([k, v]) => h('tr', {}, h('td', {}, h('span', { class: 'chip' }, h('i', { style: `background:${lcpColor(rid, k)}` }), lcpName(rid, k))), ...[0, 1, 2].map(i => h('td', { class: 'num' }, v[i] != null ? `${Math.round(100 * v[i])}%` : ''))))))),
    h('p', { class: 'hint' }, 'The share of our runs of the count in which the group wins at least that many seats.'));
  // first preferences: counted so far v projected final
  const L = lcLive(rid);
  if (L) { const rows = Object.entries(B.fp).filter(([k, v]) => v >= 0.004);
    const nowSh = (k) => { const g = lcpGroup(rid, k); return g && L.r.formal ? (g.votes || 0) / L.r.formal : 0; };
    out.push(h('h3', {}, 'First preferences: counted so far and projected'), h('div', { class: 'lcp-bars' }, ...rows.flatMap(([k, v]) => [h('span', {}, lcpName(rid, k)),
      h('div', { class: 'bar', title: `${pct(nowSh(k))} counted so far; ${pct(v)} projected (${(6 * v).toFixed(2)} quotas)` }, h('i', { class: 'now', style: `width:${Math.min(100, 100 * nowSh(k) / 0.5)}%;background:${lcpColor(rid, k)}` }), h('i', { style: `width:${Math.min(100, 100 * v / 0.5)}%;height:6px;top:auto;bottom:0;background:${lcpColor(rid, k)}` })),
      h('span', { class: 'n' }, pct(v))])),
      h('p', { class: 'hint' }, 'Pale bar: the share counted so far. Thin bar and figure: our projected final share, once the votes still to come are in. Each third of the bar is one quota (16.7%).'));
    const inf = B.info || {}; const T = { day: 'Election day', early: 'Early votes', postal: 'Postal votes', absent: 'Absent and provisional' };
    const trs = Object.keys(T).filter(t => inf[t]).map(t => h('tr', {}, h('td', {}, T[t]), h('td', { class: 'num' }, fmt(inf[t].counted)), h('td', { class: 'num' }, fmt(inf[t].to_come)), h('td', { class: 'hint' }, inf[t].how === 'upper-house count' ? 'upper-house count' : 'election day + lower-house gap')));
    if (trs.length) out.push(h('h3', {}, 'Votes still to come'), h('div', { class: 'tablewrap' }, h('table', { class: 'data' }, h('thead', {}, h('tr', {}, h('th', {}, ''), h('th', { class: 'num' }, 'Counted'), h('th', { class: 'num' }, 'Still to come'), h('th', {}, 'Read as'))), h('tbody', {}, ...trs))),
      h('p', { class: 'hint' }, `About ${fmt(inf.final)} formal votes expected in all. Still to come: expected from the lower-house count and the VEC's early and postal figures, less what the upper house has counted.`)); }
  // the count stepper
  if (B.snaps && B.snaps.length > 1) {
    const steps = B.steps, snaps = B.snaps; let i = 0;
    const keys = Object.keys(snaps[0].q).sort((a, b) => snaps[0].q[b] - snaps[0].q[a]);
    const nameOf = (k) => lcpName(rid, k);
    const what = h('div', { class: 'what' }), bars = h('div', { class: 'lcp-bars' }), rng = h('input', { type: 'range', min: '0', max: String(snaps.length - 1), value: '0', 'aria-label': 'Count step' });
    const elec = (n) => { const e = {}; for (const k of snaps[n].el) e[k] = (e[k] || 0) + 1; return e; };
    const draw = () => { rng.value = String(i); const S = snaps[i], E = elec(i);
      what.textContent = i === 0 ? 'Projected first preferences, in quotas (a quota is a sixth of the formal vote, plus one).' : (() => { const [a, k, q] = steps[i - 1]; const nm = nameOf(k); const was = snaps[i - 1].el.filter(x => x === k).length;
        return `Step ${i}: ` + (a === 'quota' ? `${nm} reaches a quota (${q.toFixed(2)}): seat ${was + 1} for the group; the surplus stays with its next candidate` : a === 'fill' ? `${nm} takes the last seat with ${q.toFixed(2)} quotas` : was ? `${nm}'s next candidate is excluded on ${q.toFixed(2)} quotas; those votes move on` : `${nm} excluded on ${q.toFixed(2)} quotas; its votes move on`); })();
      bars.innerHTML = '';
      for (const k of keys) { const q = S.q[k], e = E[k] || 0, out2 = q == null && !e;
        bars.append(h('span', { class: e ? 'el' : out2 ? 'out' : '' }, nameOf(k) + (e ? ` ✓${e > 1 ? '×' + e : ''}` : '')),
          h('div', { class: 'bar' }, h('i', { style: `width:${Math.min(100, 100 * ((q || 0)) / 3)}%;background:${lcpColor(rid, k)}` })),
          h('span', { class: 'n' }, q != null ? q.toFixed(2) : e ? 'elected' : '')); }
      bars.append(h('span', { class: 'hint' }, 'Exhausted'), h('div', { class: 'bar' }, h('i', { style: `width:${Math.min(100, 100 * S.ex / 3)}%;background:var(--fg-3)` })), h('span', { class: 'n' }, S.ex.toFixed(2))); };
    rng.addEventListener('input', () => { i = +rng.value; draw(); });
    const btn = (lab, f, aria) => h('button', { type: 'button', 'aria-label': aria, onclick: () => { i = Math.max(0, Math.min(snaps.length - 1, f(i))); draw(); } }, lab);
    out.push(h('h3', {}, 'The projected count, step by step'), h('div', { class: 'lcp-step' }, btn('⏮', () => 0, 'First step'), btn('‹', x => x - 1, 'Previous step'), rng, btn('›', x => x + 1, 'Next step'), btn('⏭', () => snaps.length - 1, 'Last step'), what), bars,
      h('p', { class: 'hint' }, 'Votes in quotas at each step of our projected count (the middle scenario). Each third of a bar is one quota. A group that fills a seat keeps any surplus for its next candidate; votes that run out of numbered preferences exhaust.'));
    draw();
  }
  // upper v lower, and above v below the line
  if (L) {
    const ulBox = h('div'); out.push(ulBox); let tries = 0;
    const fillUL = () => { if (!ulBox.isConnected && tries > 0) return; tries++;
      if (!(LIVE.latest && LIVE.latest.contests)) { if (tries < 40) setTimeout(fillUL, 1500); return; }
      const la = {}; let laT = 0; const reg = LCX.regions[rid];
      for (const cid of reg.districts) { const c = LIVE.latest.contests[cid]; if (!c) continue; const party = {}; for (const x of c.candidates || []) party[x.candidate_id] = x.party;
        for (const b of Object.values(c.booths || {})) if (b.reported && b.fp) for (const [k, v] of Object.entries(b.fp)) { const p = party[k], f = p === 'LIB' || p === 'NAT' ? 'COAL' : ['ALP', 'GRN', 'ONP', 'VSP'].includes(p) ? p : 'OTH'; la[f] = (la[f] || 0) + v; laT += v; } }
      if (!laT) return; const fams = ['COAL', 'ALP', 'GRN', 'ONP', 'VSP', 'OTH']; ulBox.innerHTML = '';
      ulBox.append(h('h3', {}, 'Upper v lower house'), h('div', { class: 'tablewrap' }, h('table', { class: 'data' }, h('thead', {}, h('tr', {}, h('th', {}, ''), ...fams.map(f => h('th', { class: 'num' }, PARTY_NAME[f] === 'Other' ? 'Others' : PARTY_NAME[f])))),
        h('tbody', {}, h('tr', {}, h('td', {}, 'Upper house'), ...fams.map(f => h('td', { class: 'num' }, pct(L.sh[f] || 0)))), h('tr', {}, h('td', {}, 'Lower house'), ...fams.map(f => h('td', { class: 'num' }, pct((la[f] || 0) / laT)))),
          h('tr', {}, h('td', {}, 'Difference'), ...fams.map(f => { const d = (L.sh[f] || 0) - (la[f] || 0) / laT; return h('td', { class: 'num' }, `${d >= 0 ? '+' : '−'}${Math.abs(100 * d).toFixed(1)}`); }))))),
        h('p', { class: 'hint' }, 'First preferences counted so far in each house, across the region\'s electorates. The two houses aren\'t counted to the same point yet (the lower house is further through its early votes), so part of the gap is timing. Booth by booth: the map, under Upper house.')); };
    fillUL();
    const gs = L.groups.filter(g => g.votes > 0 && g.atl != null);
    if (gs.length) out.push(h('h3', {}, 'Above and below the line'), h('div', { class: 'lcp-ab' }, ...gs.flatMap(g => [h('span', {}, `${g.letter ? g.letter + '. ' : ''}${niceParty(g.name).replace(/ Victoria$/, '')}`),
      h('div', { class: 'bar', title: `${fmt(g.atl)} above the line, ${fmt(g.btl)} below` }, h('i', { style: `width:${100 * g.atl / g.votes}%;background:${partyColor(g.fam)}` }), h('i', { style: `width:${100 * g.btl / g.votes}%;background:${partyColor(g.fam)};opacity:.4` })),
      h('span', { class: 'n' }, pct(g.btl / g.votes, 0))])),
      h('p', { class: 'hint' }, `Solid: votes above the line for the group. Pale, and the figure: below the line, numbering its candidates. Overall ${pct(gs.reduce((a, g) => a + g.btl, 0) / gs.reduce((a, g) => a + g.votes, 0))} of votes counted so far are below the line.`));
  }
  if (B.follow) { const f = Object.entries(B.follow).filter(([k]) => k !== 'donkey' && B.follow[k] >= 0.03).sort((a, b) => b[1] - a[1]);
    out.push(h('p', { class: 'hint', style: 'margin-top:12px' }, `Card-following in the projection (each party's share of voters who copy its how-to-vote card exactly, from the 2025 Senate in this region): ${f.map(([k, v]) => `${lcpShort(rid, k)} ${Math.round(100 * v)}%`).join(', ')}. Numbering straight across from column A: ${pct(B.follow.donkey || 0, 1)} of votes.`)); }
  return out;
}
'''
anchor = '// ---- the upper-house count tonight (site/data/live/lc_latest.json'
rep(anchor, JS.strip('\n') + '\n' + anchor)

# dashboard: load and show the projection panel above the count so far
rep("  try { await Promise.all([ensureLc(), ensureLcx()]); } catch (e) { box.innerHTML = ''; box.append(h('div', { class: 'panel' }, h('div', { class: 'empty' }, 'Couldn\\'t load the upper house.'))); return; }\n  if (state.election !== eid || DASH.house !== 'lc') return;",
    "  try { await Promise.all([ensureLc(), ensureLcx(), eid === LIVE.election ? ensureLcProj().catch(() => null) : null]); } catch (e) { box.innerHTML = ''; box.append(h('div', { class: 'panel' }, h('div', { class: 'empty' }, 'Couldn\\'t load the upper house.'))); return; }\n  if (state.election !== eid || DASH.house !== 'lc') return;")
rep("  if (eid === LIVE.election && LIVE.lc) { const lp = lcLivePanel(); if (lp) box.append(lp); }",
    "  if (eid === LIVE.election && LIVE.lc) { const pp = lcProjPanel(); if (pp) box.append(pp); const lp = lcLivePanel(); if (lp) box.append(lp); }")
# region page: a projection section after the count
rep("  Promise.all([ensureLcx(), ensureLc()]).then(() => { root.innerHTML = ''; drawRegion(root, rid); })",
    "  Promise.all([ensureLcx(), ensureLc(), ensureLcProj().catch(() => null)]).then(() => { root.innerHTML = ''; drawRegion(root, rid); })")
rep("  const secs = [...(liveLc ? [['count', 'The count']] : []),",
    "  const projLc = liveLc ? lcProjNodes(rid) : [];\n  const secs = [...(liveLc ? [['count', 'The count']] : []), ...(projLc.length ? [['proj', 'Projection']] : []),")
rep("  if (liveLc) { const s0 = h('section', { class: 'sec', id: 's-count' }, h('h2', {}, 'The count so far'), ...liveLc); body.append(s0); }",
    "  if (liveLc) { const s0 = h('section', { class: 'sec', id: 's-count' }, h('h2', {}, 'The count so far'), ...liveLc); body.append(s0); }\n  if (projLc.length) body.append(h('section', { class: 'sec', id: 's-proj' }, h('h2', {}, 'Our projection'), ...projLc));")
# refresh: poll the projection with the count
rep("  if (await pollLc()) {   // the upper-house count moved: redraw what shows it",
    "  if ((await pollLc()) | (LCPROJ.j || (activeView() === 'dash' && DASH.house === 'lc') ? await pollLcProj() : false)) {   // the upper-house count (or its projection) moved: redraw what shows it")
open(p, 'w').write(s)
print('ok', len(s))
