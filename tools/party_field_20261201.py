"""Site patch (1 Dec): show 'Party to show' only for layers that depend on the party. One rule, used everywhere the field is
shown or hidden: hidden for the Regions view and for whole-picture layers (leader on first preferences, winner after
preferences, projection winner, called seats, census, leader in the upper house). Before: switching Show to Booths or
Electorates in the upper house left the party buttons up under 'Leader in the upper house'.
Usage: python3 tools/party_field_20261201.py site/index.html"""
import sys
p = sys.argv[1]; s = open(p).read()
assert 'NOPARTY_METRICS' not in s, 'already applied'
def rep(old, new, n=1):
    global s
    assert s.count(old) == n, (old[:80], s.count(old)); s = s.replace(old, new)
helper = ("const NOPARTY_METRICS = ['primary', 'tcpwin', 'projwin', 'called', 'census', 'lclead'];   // whole-picture layers: the party buttons do nothing there\n"
          "function partyOff() { return state.unit === 'lc' || NOPARTY_METRICS.includes(state.metric); }\n")
rep('function setUnit(u) {', helper + 'function setUnit(u) {')
rep("el('f-party').hidden = u === 'lc' || state.metric === 'primary' || state.metric === 'tcpwin' || state.metric === 'projwin' || state.metric === 'called' || state.metric === 'census';",
    "el('f-party').hidden = partyOff();")
rep("el('f-party').hidden = state.metric === 'primary' || state.metric === 'lclead' || state.metric === 'tcpwin' || state.metric === 'projwin' || state.metric === 'called' || state.metric === 'census';",
    "el('f-party').hidden = partyOff();")
rep("el('f-party').hidden = state.metric === 'tcpwin';", "el('f-party').hidden = partyOff();")
open(p, 'w').write(s); print('ok')
