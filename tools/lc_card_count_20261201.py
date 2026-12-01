"""Site patch (1 Dec): the Dashboard's upper-house region cards open with our projected count (Simon: click a region map,
then watch the count). Clicking a card now shows the projected count, step by step, with Play, above the count so far.
Usage: python3 tools/lc_card_count_20261201.py site/index.html
"""
import sys
p = sys.argv[1]; s = open(p).read()
assert 'lcdetail-proj' not in s, 'already applied'
def rep(old, new, count=1):
    global s
    assert s.count(old) == count, (old[:100], s.count(old))
    s = s.replace(old, new)
rep("  const seats = [...(dots ? dots.querySelectorAll('i') : [])].map(i => ({ t: i.title, part: i.classList.contains('part'), col: i.style.background })).filter(x => x.t);\n  const d = h('div', { class: 'lcdetail', 'data-rid': rid },",
    "  const seats = [...(dots ? dots.querySelectorAll('i') : [])].map(i => ({ t: i.title, part: i.classList.contains('part'), col: i.style.background })).filter(x => x.t);\n  const st = LCPROJ.j ? lcStepper(rid) : null;\n  const d = h('div', { class: 'lcdetail', 'data-rid': rid },")
rep("    seats.length ? h('div', { class: 'lcseatlist' }, h('h4', {}, 'Five seats, on first-preference quotas so far'),",
    "    st ? h('div', { class: 'lcdetail-proj' }, h('h4', {}, 'Our projected count, step by step'), h('div', { class: 'hint', style: 'margin:-2px 0 6px' }, `${lcpWhen()}. Press Play to watch the five seats fill.`), ...st.nodes) : '',\n    seats.length ? h('div', { class: 'lcseatlist' }, h('h4', {}, 'Five seats, on first-preference quotas so far'),")
rep(".lcc-seats { display: flex;", ".lcdetail-proj { margin: 6px 0 14px; padding-bottom: 10px; border-bottom: 1px solid var(--line); }\n.lcc-seats { display: flex;")
open(p, 'w').write(s); print('ok')
