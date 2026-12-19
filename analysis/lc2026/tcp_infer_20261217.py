"""Infer each minor party's preference between the two 2CP candidates from booth-level 2CP counts (bounded regression,
pooled across seats with the same pair), then combine 'GRN over LIB' and 'ALP over LIB' into a Greens share of the
Labor/Greens split (Bradley-Terry odds). Compare with the lower-house distribution targets."""
import json, sys, gzip
import numpy as np
from collections import defaultdict
from scipy.optimize import lsq_linear
src = sys.argv[1]
d = json.load(gzip.open(src) if src.endswith('.gz') else open(src))
cs = d['contests']
import os
fam = (lambda p: {'NAT': 'LIB'}.get(p, p if p in ('ALP','GRN','LIB','ONP') else 'MIN')) if os.environ.get('POOL') else (lambda p: {'NAT': 'LIB', 'IND': 'OTH'}.get(p, p))
MAJ = ('ALP', 'GRN', 'LIB', 'ONP')
rows = defaultdict(list)
for cid, c in cs.items():
    party = {x['candidate_id']: fam(x['party']) for x in c['candidates']}
    for b in (c.get('booths') or {}).values():
        t = b.get('tcp') or {}
        if len(t) != 2 or not sum(t.values()) or not b.get('fp'): continue
        ids = sorted(t, key=lambda i: party[i]); pr = tuple(party[i] for i in ids)
        if pr not in (('ALP', 'LIB'), ('GRN', 'LIB'), ('ALP', 'GRN'), ('LIB', 'ONP')): continue
        a = ids[0]
        x = defaultdict(float)
        for i, v in b['fp'].items():
            if i in ids: continue
            x[party.get(i, 'OTH')] += v
        rows[pr].append((t[a] - b['fp'].get(a, 0), dict(x)))
est = {}
for pr, R in rows.items():
    ps = sorted({p for _, x in R for p in x})
    X = np.array([[x.get(p, 0) for p in ps] for _, x in R]); y = np.array([r[0] for r in R], float)
    keep = X.sum(0) > 300
    ps = [p for p, k in zip(ps, keep) if k]; X = X[:, keep]
    f = lsq_linear(X, y, bounds=(0, 1)).x
    est[pr] = dict(zip(ps, f))
    print(pr, len(R), 'booths |', ' '.join(f'{p}:{v*100:.0f}' for p, v in sorted(zip(ps, f), key=lambda z: -X[:, ps.index(z[0])].sum())))
LA = json.load(open('analysis/lc2026/la_flows_2026.json'))['state']
print('\nGreens share of Labor/Greens split: from 2CP (Bradley-Terry) v actual distributions')
odd = lambda q: max(q, .01) / max(1 - q, .01)
out = {}
for p in sorted(set(est.get(('ALP', 'LIB'), {})) & set(est.get(('GRN', 'LIB'), {}))):
    a, g = est[('ALP', 'LIB')][p], est[('GRN', 'LIB')][p]
    s = odd(g) / (odd(g) + odd(a))
    t = LA.get(p) or (LA.get('IND') if p == 'OTH' else None)
    act = t[1] / (t[0] + t[1]) if t and t[0] + t[1] else None
    out[p] = s
    print(f'  {p:4} ALP>LIB {a*100:3.0f}  GRN>LIB {g*100:3.0f}  -> GRN share {s*100:3.0f}   actual {act*100 if act else float("nan"):3.0f}')
if len(sys.argv) > 2: json.dump(out, open(sys.argv[2], 'w'))
