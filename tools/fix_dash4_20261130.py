"""Dashboard round 4 (30 Nov 2026): the chamber bar and its key go back into Statewide as they were (the head keeps the stats),
with the seat numbers in the key in bold and the key a touch larger so the counts stand out."""
import sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    c = s.count(old); assert c == n, (old[:90], c); s = s.replace(old, new)
a = s.index("  if (live && LIVE.available) { const hs = el('dash-head').querySelector(':scope > .stats'); if (hs) {")
b = s.index("hs.before(h('div', { class: 'dh-seats' }, big, wrap)); } }", a) + len("hs.before(h('div', { class: 'dh-seats' }, big, wrap)); } }")
assert s[b] == '\n'; s = s[:a] + s[b + 1:]
rep("h('span', { class: 'chip' }, h('i', { style: `background:${partyColor(p)}` }), `${PARTY_NAME[p]} ${seatsNow[p] || 0}${seatsLean[p] ? ' (+' + seatsLean[p] + ' leaning)' : ''}`)",
    "h('span', { class: 'chip' }, h('i', { style: `background:${partyColor(p)}` }), `${PARTY_NAME[p]} `, h('b', {}, String(seatsNow[p] || 0)), seatsLean[p] ? ` (+${seatsLean[p]} leaning)` : '')")
rep("table.data th.pcol, table.data td.pcol { text-align: left; }\n",
    "table.data th.pcol, table.data td.pcol { text-align: left; }\n#dash-state .tally-key { font-size: 14px; gap: 8px 16px; } #dash-state .tally-key .chip b { font-weight: 800; color: var(--fg); font-size: 15px; } #dash-state .tally { height: 22px; }\n")
open(p, 'w', encoding='utf-8').write(s); print('ok')
