"""Site patch (1 Dec, after the upper-house push): hide the early-voting-centre squares on the upper-house booth layers.
The squares are lower-house early votes (who leads the early votes counted at each centre); under 'Leader in the upper
house' and the other upper-house layers they were drawn as if they were upper-house results. Usage: python3 tools/lc_evc_hide_20261201.py site/index.html"""
import sys
p = sys.argv[1]; s = open(p).read()
assert 'evcOn()' not in s, 'already applied'
def rep(old, new, n=1):
    global s
    assert s.count(old) == n, (old[:80], s.count(old)); s = s.replace(old, new)
rep("async function renderMap() {", "function evcOn() { return state.unit === 'booth' && state.election === LIVE.election && !(typeof LC_METRICS !== 'undefined' && LC_METRICS.includes(state.metric)); }   // EVC squares are lower-house early votes\nasync function renderMap() {")
rep("{ const on = state.unit === 'booth' && state.election === LIVE.election; el('evc-checks')", "{ const on = evcOn(); el('evc-checks')")
rep("const v = state.unit === 'booth' && state.election === LIVE.election && state.showEvc ? 'visible' : 'none';", "const v = evcOn() && state.showEvc ? 'visible' : 'none';")
rep("evcLegend(state.unit === 'booth' && state.election === LIVE.election && state.showEvc && !!(EVC.list && EVC.list.length));", "evcLegend(evcOn() && state.showEvc && !!(EVC.list && EVC.list.length));")
open(p, 'w').write(s); print('ok')
