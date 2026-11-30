"""Dashboard round 3 (30 Nov 2026): the seat numbers above the bar, toned down: smaller numbers, party name centred under each,
no repeated 'leaning' count (the +n beside the number says it)."""
import sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    c = s.count(old); assert c == n, (old[:90], c); s = s.replace(old, new)
rep(".dh-seats { margin-top: 16px; background: var(--surface); border-radius: 14px; padding: 12px 16px 8px; }",
    ".dh-seats { margin-top: 14px; background: var(--surface); border-radius: 14px; padding: 10px 16px 8px; }")
rep(".tk-big { display: flex; flex-wrap: wrap; gap: 6px 26px; align-items: flex-end; margin-bottom: 8px; }",
    ".tk-big { display: flex; flex-wrap: wrap; gap: 6px 22px; align-items: flex-end; margin-bottom: 6px; }")
rep(".tk-big .tk { display: flex; flex-direction: column; line-height: 1.1; }",
    ".tk-big .tk { display: flex; flex-direction: column; align-items: center; text-align: center; line-height: 1.1; min-width: 44px; }")
rep(".tk-big .tk b { font-family: var(--font-display); font-weight: 800; font-size: 34px; line-height: 1; font-variant-numeric: tabular-nums; }",
    ".tk-big .tk b { font-family: var(--font-display); font-weight: 800; font-size: 22px; line-height: 1; font-variant-numeric: tabular-nums; }")
rep(".tk-big .tk b small { font-size: 15px; font-weight: 700; margin-left: 4px; opacity: .7; }",
    ".tk-big .tk b small { font-size: 12px; font-weight: 700; margin-left: 3px; opacity: .7; }")
rep(".tk-big .tk span { font-size: 13px; color: var(--fg-2); margin-top: 3px; }",
    ".tk-big .tk span { font-size: 12px; color: var(--fg-2); margin-top: 2px; white-space: nowrap; }")
rep("@media (max-width: 640px) { .tk-big { gap: 6px 16px; } .tk-big .tk b { font-size: 26px; } }",
    "@media (max-width: 640px) { .tk-big { gap: 6px 16px; } .tk-big .tk b { font-size: 20px; } }")
rep("h('span', {}, PARTY_NAME[p] + (seatsLean[p] ? ` · ${seatsLean[p]} leaning` : ''))",
    "h('span', { title: seatsLean[p] ? `${seatsNow[p] || 0} called, ${seatsLean[p]} leaning` : `${seatsNow[p] || 0} called` }, PARTY_NAME[p])")
open(p, 'w', encoding='utf-8').write(s); print('ok')
