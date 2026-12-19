"""Re-run the upper-house projection on the final count with each minor party's Labor-v-Greens split refitted to the 2026
lower-house distributions (analysis/lc2026/la_flows_2026.json): region figure where the party had >= 2,000 votes excluded there,
else statewide. Party-specific tilt: move ballots between 'Labor above Greens' and 'Greens above Labor' until the Greens' share of
the two matches. Prints the last-seat contest and winners; optional full scenario set."""
import sys, json, os
from collections import Counter
sys.path.insert(0, '.')
import lcproj
rid = sys.argv[1]; mode = sys.argv[2] if len(sys.argv) > 2 else 'central'
LA = json.load(open(os.environ.get('LAFLOWS', 'la_flows_2026.json')))
ALIAS = {'OTH': 'IND'}
def target(p):
    if os.environ.get("UNIFORM"): return float(os.environ["UNIFORM"])
    k = p.split(':')[0]
    for src, mn in (((LA["by_region"].get(rid, {}), 2000),) if not os.environ.get("STATEONLY") else ()) + ((LA["state"], 0),):
        for key in (k, ALIAS.get(k, k)):
            v = src.get(key)
            if v and v[2] >= mn and v[0] + v[1] > 0:
                return v[1] / (v[0] + v[1])
    return None
def gshare(C):
    g = a = 0
    for seq, x in C.items():
        s = list(seq); ia = s.index('ALP') if 'ALP' in s else None; ig = s.index('GRN') if 'GRN' in s else None
        if ia is None and ig is None: continue
        if ig is not None and (ia is None or ig < ia): g += x
        else: a += x
    return g / (g + a) if g + a else None
LOG = {}
ORIG = lcproj.tilt_units
def refit_units(U, f, pair=('ALP', 'GRN'), keep=lcproj.NO_TILT):
    out = {}
    for party, C in U.items():
        if party in lcproj.NO_TILT: out[party] = C; continue
        s = gshare(C); t = target(party)
        if s is None or t is None: out[party] = C; continue
        if t >= s: ff = (t - s) / (1 - s) if s < 1 else 0; out[party] = ORIG({party: C}, ff, ('ALP', 'GRN'), set())[party]
        else: ff = (s - t) / s; out[party] = ORIG({party: C}, ff, ('GRN', 'ALP'), set())[party]
        LOG[party] = (round(100 * s), round(100 * t), round(100 * gshare(out[party])))
    return out
orig = lcproj.tilt_units
if mode != 'base':
    lcproj.tilt_units = lambda U, f, pair=('ALP', 'GRN'), keep=lcproj.NO_TILT: refit_units(U, f, pair, keep) if pair == ('ALP', 'GRN') else orig(U, f, pair, keep)
cap = {}
oc = lcproj.count
def cnt(B, n, **kw):
    kw['log'] = True; el, tr = oc(B, n, **kw); cap['snaps'] = tr['snaps']; return el, tr
scen = [dict(minimum=5, diff=1.0, htv=1.0, years='b', tilt=0.0)]
if mode == 'full':
    scen = None
else:
    lcproj.count = cnt
r = lcproj.run('../../site/data', 'cards_vic2026_lc.json', scen=scen, draws=0 if mode != 'full' else 4, verbose=False, only={rid})
R = r['regions'][rid]
print(rid, mode, '| seats', R['seatsets'][:3], '| chance', {k: v for k, v in R['chance'].items() if k in ('ALP', 'GRN', 'VSP')})
if 'snaps' in cap:
    last = [s['q'] for s in cap['snaps'] if len(s['q']) <= 3]
    print('   last three/two:', [{k: round(v, 3) for k, v in q.items()} for q in last[:2]])
if LOG: print('   GRN share of ALP/GRN, base -> LA target -> refit:', LOG)
