"""Dashboard head, condensed (30 Nov 2026): on the night and after, the house buttons sit under the title (beside the year picker);
the live line is a small green pill with Refresh and a jump to Seat by seat; the key seat stats stay; the counting detail (vote types,
progress, count stats) folds into "What's counted"; Latest counts folds too (open state remembered); the latest post shows as the
one-line ticker; the Statewide notes fold under the table; the Primary column is left-aligned. Pre-election and past elections unchanged."""
import sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    c = s.count(old); assert c == n, (old[:80], c); s = s.replace(old, new)
CSS = """
/* dashboard head, condensed on the night */
#dash-head .dh-title .house { margin-top: 14px; }
.live-pill { margin-top: 12px; display: inline-flex; flex-wrap: wrap; align-items: center; gap: 4px 8px; background: color-mix(in srgb, var(--grn) 13%, var(--surface)); border: 1px solid color-mix(in srgb, var(--grn) 38%, transparent); border-radius: 999px; padding: 4px 6px 4px 12px; font-size: 14px; }
.live-pill .pulse { margin-right: 0; } .live-pill .lp-t { color: var(--fg-2); }
.live-pill .lp-btn { border: 0; background: var(--surface); border-radius: 999px; padding: 3px 10px; font: inherit; font-size: 13px; font-weight: 600; color: var(--accent); cursor: pointer; }
.live-pill .lp-jump { font-weight: 700; font-size: 13px; color: #fff; background: var(--accent); border-radius: 999px; padding: 3px 11px; text-decoration: none; }
details.wc, details.lfd { margin-top: 10px; background: var(--surface); border: 1px solid var(--line); border-radius: 14px; padding: 8px 14px; }
details.wc > summary, details.lfd > summary { cursor: pointer; font-size: 14px; }
details.wc[open] > summary, details.lfd[open] > summary { margin-bottom: 8px; }
details.lfd .lf-h { display: none; } details.wc .tablewrap { margin-top: 10px !important; }
details.more-note { margin-top: 8px; } details.more-note > summary { cursor: pointer; color: var(--accent); font-size: 13px; }
table.data th.pcol, table.data td.pcol { text-align: left; }
@media (max-width: 640px) { #dash-head .stats { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 12px 10px; } #dash-head .stats .stat { border: 0 !important; padding: 0 !important; } #dash-head .stats .stat .v { font-size: 22px; } .live-pill { border-radius: 16px; } }
</style>"""
rep("</style>", CSS)
# title column: the house buttons join it when compact
rep("""  head.append(h('div', { class: 'row', style: 'justify-content:space-between;align-items:flex-start;flex-wrap:wrap;gap:16px' },
    h('div', {}, h('h2', { class: 'dash-title' }, e.name + (eid.startsWith('fed') ? ' · Victoria' : '')), h('div', { class: 'hint' }, fmtDay(e.date) + (prevE ? ` · compared with ${prevE.name}` : ''))),
    yearPicker(eid)));""",
"""  const compact = live && LIVE.available;   // on the night and after: a compact head, so the seats are near the top
  const titleCol = h('div', { class: 'dh-title' }, h('h2', { class: 'dash-title' }, e.name + (eid.startsWith('fed') ? ' · Victoria' : '')), h('div', { class: 'hint' }, fmtDay(e.date) + (prevE ? ` · compared with ${prevE.name}` : '')));
  head.append(h('div', { class: 'row', style: 'justify-content:space-between;align-items:flex-start;flex-wrap:wrap;gap:16px' }, titleCol, yearPicker(eid)));""")
rep("  if (hasLc) head.append(h('div', { class: 'house'", "  if (hasLc) (compact ? titleCol : head).append(h('div', { class: 'house'")
# live line -> pill
rep("""    else head.append(h('div', { style: 'margin-top:10px' }, h('span', { class: 'pulse' }), h('strong', {}, `Live · ${fmtTime(LIVE.fetchedAt)}`), h('span', { class: 'hint' }, ` · ${totalsText(t)}`),
      h('span', { style: 'margin-left:10px' }, h('button', { class: 'btn', onclick: () => pollLive(true).then(renderDash) }, 'Refresh now'))), voteTypeTable(t));""",
"""    else head.append(h('div', { class: 'live-pill' }, h('span', { class: 'pulse' }), h('strong', {}, `Live · ${fmtTime(LIVE.fetchedAt)}`),
      h('span', { class: 'lp-t' }, t.votes ? `${fmt(t.votes)} votes counted${t.enrol ? `, ${Math.round(100 * t.votes / t.enrol)}% of enrolment` : ''}` : 'counting under way'),
      h('button', { type: 'button', class: 'lp-btn', onclick: () => pollLive(true).then(renderDash) }, 'Refresh'),
      h('a', { class: 'lp-jump', href: '#dash-table', onclick: (ev) => { ev.preventDefault(); const pn = el('dash-table').closest('.panel'); if (pn) pn.scrollIntoView({ behavior: 'smooth', block: 'start' }); } }, 'Seat by seat ↓')));""")
# stats: key ones stay, counting ones fold into What's counted
a = s.index("  head.append(h('div', { class: 'stats', style: 'margin-top:12px' },\n    stat(`${declared + called}")
b = s.index("lower-house candidates') : ''));\n", a) + len("lower-house candidates') : ''));\n")
blk = s[a:b]
body = blk[len("  head.append(h('div', { class: 'stats', style: 'margin-top:12px' },\n"):-len("));\n")]
cut = body.index("    stat(fmt(cur.formal)")
key, cnt = body[:cut].rstrip().rstrip(','), body[cut:]
new = ("  const keyStats = [\n" + key + "];\n  const countStats = [\n" + cnt + "];\n"
       "  if (compact) {\n"
       "    head.append(h('div', { class: 'stats', style: 'margin-top:12px' }, ...keyStats));\n"
       "    const pc = (n, of) => of ? ` · ${Math.round(100 * n / of)}%` : '';\n"
       "    head.append(keepOpen(h('details', { class: 'wc' }, h('summary', {}, h('strong', {}, 'What\\u2019s counted'),\n"
       "      h('span', { class: 'hint' }, ` · booths ${fmt(t.reported)} / ${fmt(t.booths)} · early votes${pc(t.byType.early || 0, t.earlyReg)} · postal votes${pc(t.byType.postal || 0, t.postalRet || t.postalReg)} · ${fmt(cur.formal)} formal votes`)),\n"
       "      h('div', { class: 'hint', style: 'margin:2px 0 10px' }, totalsText(t)), h('div', { class: 'stats' }, ...countStats), voteTypeTable(t)), 'eba_wc_open'));\n"
       "  } else head.append(h('div', { class: 'stats', style: 'margin-top:12px' }, ...keyStats, ...countStats));\n")
s = s[:a] + new + s[b:]
# latest counts folds
rep("  if (live && LIVE.available) { const lc = latestCounts(rows); if (lc) head.append(lc); }",
    "  if (live && LIVE.available) { const lc = latestCounts(rows); if (lc) { const f = lc.querySelector('.lf-row'); head.append(keepOpen(h('details', { class: 'lfd' }, h('summary', {}, h('strong', {}, 'Latest counts'), f ? h('span', { class: 'hint' }, ' · ' + [...f.children].map(x => x.textContent.trim()).filter(Boolean).join(' · ')) : ''), lc), 'eba_lf_open')); } }")
rep("function latestCounts(rows) {",
    "function keepOpen(d, key) { try { if (localStorage.getItem(key) === '1') d.open = true; } catch (e) {} d.addEventListener('toggle', () => { try { localStorage.setItem(key, d.open ? '1' : '0'); } catch (e) {} }); return d; }   // a fold that remembers being open\nfunction latestCounts(rows) {")
# statewide: Primary left-aligned, notes fold
rep("h('th', { class: 'num' }, pre ? `${prevE ? prevE.name.replace('Victorian state election ', '') : ''} primary` : 'Primary')",
    "h('th', { class: 'pcol' }, pre ? `${prevE ? prevE.name.replace('Victorian state election ', '') : ''} primary` : 'Primary')")
rep("h('td', { class: 'num' }, pre ? (was != null ? pct(was) : '–') : now.formal ? pct(sh) : (live ? '0.0%' : '–'), h('span', { class: 'bar pbar' }",
    "h('td', { class: 'num pcol' }, pre ? (was != null ? pct(was) : '–') : now.formal ? pct(sh) : (live ? '0.0%' : '–'), h('span', { class: 'bar pbar' }")
a = s.index("st.append(tbl, h('div', { class: 'hint', style: 'margin-top:6px' }, `${pre ?")
b = s.index("redistributions are not allowed for, so a new seat shows as a gain.')));", a)
end = b + len("redistributions are not allowed for, so a new seat shows as a gain.')));")
seg = s[a:end]
seg2 = seg.replace("st.append(tbl, h('div', { class: 'hint', style: 'margin-top:6px' }, ", "st.append(tbl, h('details', { class: 'more-note' }, h('summary', {}, 'How seats are called, and what these columns mean'), h('div', { class: 'hint', style: 'margin-top:4px' }, ", 1)
seg2 = seg2[:-len(")));")] + "))));"
s = s[:a] + seg2 + s[end:]
open(p, 'w', encoding='utf-8').write(s); print('ok')
