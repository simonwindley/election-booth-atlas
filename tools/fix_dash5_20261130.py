"""Dashboard round 5 (30 Nov 2026): on the night, the chamber bar goes back up into the head (above the stats) under a
'Statewide' title, with its key (bold seat numbers) underneath; the panel below, now just the party table, is titled 'Party by party'."""
import sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    c = s.count(old); assert c == n, (old[:90], c); s = s.replace(old, new)
rep("#dash-state .tally-key { font-size: 14px; gap: 8px 16px; } #dash-state .tally-key .chip b { font-weight: 800; color: var(--fg); font-size: 15px; } #dash-state .tally { height: 22px; }",
    "#dash-state .tally-key, .dh-seats .tally-key { font-size: 14px; gap: 8px 16px; } #dash-state .tally-key .chip b, .dh-seats .tally-key .chip b { font-weight: 800; color: var(--fg); font-size: 15px; } #dash-state .tally, .dh-seats .tally { height: 22px; }\n"
    ".dh-seats h3 { margin: 0 0 4px; font-size: 18px; } .dh-seats .tally-key .hint { font-size: 13px; }")
anchor = "pre ? h('span', { class: 'hint' }, 'as held going in') : live && doubt + (total - counting) ? h('span', { class: 'hint' }, `${total - (declared + called)} not yet called`) : ''));"
rep(anchor, anchor + "\n"
    "  { const hs = live && LIVE.available ? el('dash-head').querySelector(':scope > .stats') : null, ttl = st.parentElement && st.parentElement.querySelector(':scope > h3');\n"
    "    if (hs) { const k = st.querySelector('.tally-key'); hs.before(h('div', { class: 'dh-seats' }, h('h3', {}, 'Statewide'), wrap, k)); }   // on the night: the chamber first, in the head\n"
    "    if (ttl) ttl.textContent = hs ? 'Party by party' : 'Statewide'; }")
open(p, 'w', encoding='utf-8').write(s); print('ok')
