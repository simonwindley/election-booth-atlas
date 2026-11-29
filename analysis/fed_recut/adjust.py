"""Federal-equivalent adjustment of a re-cut: take out state MPs' personal votes, put in federal MPs' (Atlas cross-level estimates).
Usage: python3 adjust.py <re-cut fp json> <xwalk json> <state 'to' election> <federal 'to' election> <out json>
State: in each district whose sitting member stands again, their party's share is lowered by its state-member effect and the main rival's
raised by its own (the coefficients are coded +1 own member / -1 rival's member), spread over divisions by the crosswalk.
Federal: in each division whose sitting member stands again, the reverse with the federal-member effects; a sitting independent adds the
independent effect (taken from both majors). Shares renormalised to 100 with other parties scaled."""
import json, csv, sys, collections
FP, XW, STO, FTO, OUT = sys.argv[1:6]; MODE = sys.argv[6] if len(sys.argv) > 6 else 'all'   # all | federal | ind
CL = json.load(open('/mnt/user-data/uploads/Election Analyser/data/analysis/cross_level.json'))['split_tickets']
xs = {p: CL[p]['pooled']['xs']['pts'] for p in ('ALP', 'COAL')}; xf = {p: CL[p]['pooled']['xf']['pts'] for p in ('ALP', 'COAL')}; xi = {p: CL[p]['pooled']['ind_fed']['pts'] for p in ('ALP', 'COAL')}
H = list(csv.DictReader(open('/mnt/user-data/uploads/Election Analyser/data/analysis/member_history.csv')))
STAND = {'veteran', 'sophomore_gain', 'sophomore_held', 'sophomore_byelection'}
smem = {r['seat'].lower(): r['party'] for r in H if r['to'] == STO and r['category'] in STAND}
fmem = {r['seat'].lower(): r['party'] for r in H if r['to'] == FTO and r['category'] in STAND}
X = json.load(open(XW)); XD, EL = X['districts'], X['electors']
R = json.load(open(FP)); divs = R['divisions']
name = lambda cid: cid.replace('vic-', '').replace('-', ' ')
wt = collections.defaultdict(dict)   # division -> district -> share of the division's electors
for d, m in XD.items():
    for f, s in m.items(): wt[f][d] = s * EL[d]
for f in wt:
    t = sum(wt[f].values()); wt[f] = {d: v / t for d, v in wt[f].items()}
rival = {'ALP': 'COAL', 'COAL': 'ALP'}
out = {}; log = []
for f, v in divs.items():
    tot = sum(v['fp'].values()); sh = {p: 100 * n / tot for p, n in v['fp'].items()}; adj = collections.Counter()
    for d, w in wt.get(f, {}).items():
        m = smem.get(name(d))
        if m in xs and MODE == 'all': adj[m] -= w * xs[m]; adj[rival[m]] += w * xs[rival[m]]
    fm = fmem.get(v['name'].lower())
    if fm in xf and MODE in ('all', 'federal'): adj[fm] += -xf[fm]; adj[rival[fm]] -= -xf[rival[fm]]
    elif fm == 'IND': adj['ALP'] -= xi['ALP']; adj['COAL'] -= xi['COAL']; adj['IND'] += xi['ALP'] + xi['COAL']
    new = {p: max(0.0, sh.get(p, 0) + adj.get(p, 0)) for p in set(sh) | set(adj)}
    fixed = set(adj); rest = sum(x for p, x in new.items() if p not in fixed); target = 100 - sum(new[p] for p in fixed)
    for p in new:
        if p not in fixed and rest: new[p] *= target / rest
    out[f] = dict(v, fp={p: round(x * tot / 100) for p, x in new.items()})
    log.append((v['name'], fm, {p: round(x, 2) for p, x in adj.items() if abs(x) > 0.05}))
json.dump(dict(R, divisions=out, adjusted=True), open(OUT, 'w'))
print('state members', len(smem), 'federal members', len(fmem)); [print('  ', l) for l in log[:6]]
