"""Dashboard head, round 2 (30 Nov 2026), on top of fix_dash_20261130.py:
- the live pill joins the title column; the latest post shows as a card under the year picker (wide screens; the ticker stays on narrow ones)
- the seat tally comes first: big seat numbers per party above the chamber bar, moved from Statewide into the head, above the stats
- Statewide keeps the table, with a narrower Primary column so Change and Seats sit closer"""
import sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    c = s.count(old); assert c == n, (old[:90], c); s = s.replace(old, new)
rep("table.data th.pcol, table.data td.pcol { text-align: left; }\n",
    "table.data th.pcol, table.data td.pcol { text-align: left; }\n"
    "#dash-state table.data th:first-child { width: 17%; } #dash-state table.data th.pcol { width: 22%; }\n"
    "#dash-head .dh-title { min-width: 0; flex: 1 1 320px; } #dash-head .dh-title .live-pill { display: flex; width: fit-content; max-width: 100%; }\n"
    ".dh-right { display: flex; flex-direction: column; align-items: flex-end; gap: 14px; position: relative; z-index: 1; }\n"
    ".dh-right > .fd-dcard { flex: none; width: 440px; max-width: 100%; padding: 8px; gap: 12px; }\n"
    "@media (min-width: 1101px) { #dash-head > .row:first-child { flex-wrap: nowrap !important; } #dash-head .dh-title { flex: 1 1 auto; min-width: 0; } .dh-right { flex: 0 0 auto; } }\n"
    ".dh-right > .fd-dcard .fd-img { width: 96px; aspect-ratio: 4 / 5; min-height: 0; align-self: flex-start; background: #F6F2EA; }\n"
    ".dh-right > .fd-dcard .fd-img img { object-fit: contain; }\n"
    ".dh-right > .fd-dcard .fd-txt { font-size: 14px; line-height: 1.4; -webkit-line-clamp: 3; }\n"
    ".dh-seats { margin-top: 16px; background: var(--surface); border-radius: 14px; padding: 12px 16px 8px; }\n"
    ".dh-seats .tally-wrap { padding-top: 16px; } .dh-seats .tally { height: 22px; border-radius: 6px; }\n"
    ".tk-big { display: flex; flex-wrap: wrap; gap: 6px 26px; align-items: flex-end; margin-bottom: 8px; }\n"
    ".tk-big .tk { display: flex; flex-direction: column; line-height: 1.1; }\n"
    ".tk-big .tk b { font-family: var(--font-display); font-weight: 800; font-size: 34px; line-height: 1; font-variant-numeric: tabular-nums; }\n"
    ".tk-big .tk b small { font-size: 15px; font-weight: 700; margin-left: 4px; opacity: .7; }\n"
    ".tk-big .tk span { font-size: 13px; color: var(--fg-2); margin-top: 3px; } .tk-big .tk.open b { color: var(--fg-3); }\n"
    "@media (max-width: 640px) { .tk-big { gap: 6px 16px; } .tk-big .tk b { font-size: 26px; } }\n")
# year picker gets a right-hand column the latest post card can join
rep("head.append(h('div', { class: 'row', style: 'justify-content:space-between;align-items:flex-start;flex-wrap:wrap;gap:16px' }, titleCol, yearPicker(eid)));",
    "head.append(h('div', { class: 'row', style: 'justify-content:space-between;align-items:flex-start;flex-wrap:wrap;gap:16px' }, titleCol, compact ? h('div', { class: 'dh-right' }, yearPicker(eid)) : yearPicker(eid)));")
rep("    else head.append(h('div', { class: 'live-pill' },", "    else titleCol.append(h('div', { class: 'live-pill' },")
# feed: the card under the year picker; the ticker after the live pill on narrow screens
rep("const lr = [...head.children].find(x => x.querySelector && x.querySelector(':scope > .pulse'))",
    "const lr = head.querySelector('.live-pill') || [...head.children].find(x => x.querySelector && x.querySelector(':scope > .pulse'))")
rep("      const vt = [...head.children].find(x => x.classList && x.classList.contains('tablewrap'));",
    "      const dr = head.querySelector('.dh-right'); if (dr) { dr.append(dashCard); dashTick.classList.add('fd-tick-wide-hide'); }\n"
    "      const vt = [...head.children].find(x => x.classList && x.classList.contains('tablewrap'));")
# the seat tally, big, in the head above the stats
anchor = "pre ? h('span', { class: 'hint' }, 'as held going in') : live && doubt + (total - counting) ? h('span', { class: 'hint' }, `${total - (declared + called)} not yet called`) : ''));"
rep(anchor, anchor + "\n"
    "  if (live && LIVE.available) { const hs = el('dash-head').querySelector(':scope > .stats'); if (hs) {   // seat numbers first: big, above the chamber bar, in the head\n"
    "    const open = total - (declared + called);\n"
    "    const big = h('div', { class: 'tk-big' }, ...order.filter(p => seatsNow[p] || seatsLean[p]).map(p => h('div', { class: 'tk' }, h('b', { style: `color:${partyColor(p)}` }, String(seatsNow[p] || 0), seatsLean[p] ? h('small', {}, `+${seatsLean[p]}`) : ''), h('span', {}, PARTY_NAME[p] + (seatsLean[p] ? ` · ${seatsLean[p]} leaning` : '')))),\n"
    "      open ? h('div', { class: 'tk open' }, h('b', {}, String(open)), h('span', {}, 'not yet called')) : '');\n"
    "    const k = st.querySelector('.tally-key'); if (k) k.remove(); hs.before(h('div', { class: 'dh-seats' }, big, wrap)); } }")
open(p, 'w', encoding='utf-8').write(s); print('ok')
