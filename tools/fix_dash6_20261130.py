"""Dashboard round 6 (30 Nov 2026): the seat numbers in the Statewide key in party colours, a bit bigger; '(+n leaning)' muted."""
import sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    c = s.count(old); assert c == n, (old[:90], c); s = s.replace(old, new)
rep("`${PARTY_NAME[p]} `, h('b', {}, String(seatsNow[p] || 0)), seatsLean[p] ? ` (+${seatsLean[p]} leaning)` : '')",
    "`${PARTY_NAME[p]} `, h('b', { style: `color:${partyColor(p)}` }, String(seatsNow[p] || 0)), seatsLean[p] ? h('span', { class: 'lean' }, ` +${seatsLean[p]} leaning`) : '')")
rep("#dash-state .tally-key .chip b, .dh-seats .tally-key .chip b { font-weight: 800; color: var(--fg); font-size: 15px; }",
    "#dash-state .tally-key .chip b, .dh-seats .tally-key .chip b { font-weight: 800; font-size: 19px; line-height: 1; margin-left: 1px; } #dash-state .tally-key .chip .lean, .dh-seats .tally-key .chip .lean { color: var(--fg-3); font-size: 13px; margin-left: 4px; } #dash-state .tally-key, .dh-seats .tally-key { align-items: baseline; }")
open(p, 'w', encoding='utf-8').write(s); print('ok')
