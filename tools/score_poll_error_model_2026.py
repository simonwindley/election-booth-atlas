"""Would a better statewide poll-error model have covered the 2026 result? The final-polls outlook (pre-election code,
rules and flows as of commit bcd4b8ef) re-simulated under four error models, all fitted only on elections before 2026
(data/analysis/poll_errors.json 'before_2026'):
  original    independent normal errors, 2.5 pts per party (as published)
  correlated  multivariate normal with the historical covariance of Labor, Coalition and Greens errors (One Nation 1.1 pts)
  fat         the same covariance with Student-t tails (4 degrees of freedom)
  fat_bias    fat, plus One Nation's consistent poll overstatement (-1.0 pt, from 3 federal elections) taken off
  regional    fat_bias, plus a shared error for each upper-house region (sd from the 2018 and 2022 backtests: Labor 2.7,
              Coalition 2.3, Greens 1.1 pts; One Nation, with no state history, as the Coalition)
  regional_flows  regional, plus one shared tilt per simulation in how every non-Coalition party's voters rank the Liberal
              against One Nation (logit sd 0.5: a judgement, wider than the Greens' 0.22 across 2019-2025, not a calibration)
  regional_b96  regional, with One Nation's spread b = 0.96 as fitted on 2026 itself (hindsight: labelled as such)
Usage: python3 tools/score_poll_error_model_2026.py prep | <model>     (prep caches the outlook's seats; writes analysis/scorecard_2026/poll_error_models.json)
"""
import os, sys, json, subprocess
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT); os.chdir(ROOT)
import src.primary_swings as ps
CACHE = os.path.join(ROOT, 'analysis/scorecard_2026/_outlook_final_seats.json'); OUT = os.path.join(ROOT, 'analysis/scorecard_2026/poll_error_models.json')
G = lambda p: 'COAL' if p in ('LIB', 'NAT', 'LCP') else p
if sys.argv[1] == 'prep':
    import sqlite3
    c = sqlite3.connect('file:data/elections.sqlite?mode=ro', uri=True)
    fin = json.loads(subprocess.check_output(['git', 'show', 'bcd4b8ef:data/analysis/primary_swings.json']))
    flows = json.loads(subprocess.check_output(['git', 'show', 'bcd4b8ef:site/data/pref_flows.json']))
    lam = {g: fin['rules'][g]['lambda'] for g in ps.GROUPS + ['MINOR']}
    lam_onp = min(1.0, max(0.0, float(np.mean([v['lambda'] for v in fin['onp_senate'].values()]))))
    o = ps.outlook_2026(c, lam, lam_onp, flows)
    W = (flows['blend_2026'].get('onp_adjusted') or {}).get('weights') or flows['blend_2026']['weights']
    json.dump({'seats': [{'seat': x['seat'], 'pr': x['primaries']} for x in o['seats']], 'W': W}, open(CACHE, 'w'))
    print('cached', len(o['seats'])); sys.exit()
model = sys.argv[1]; C = json.load(open(CACHE)); W = C['W']
import sqlite3
_c = sqlite3.connect('file:data/elections.sqlite?mode=ro', uri=True)
_nm = {cid: nm for cid, nm in _c.execute("select contest_id, contest_name from contests where election_id='vic2022'")}
REG = {_nm.get(d, d): r for d, r in _c.execute("select distinct district_id, contest_id from lc_votes where election_id='vic2022'")}
REGS = sorted(set(REG.values())); RSD = {'ALP': 0.027, 'COAL': 0.023, 'GRN': 0.011, 'ONP': 0.023}
if model == 'regional_b96':   # One Nation re-spread with b = 0.96 around each seat's modelled share, keeping its statewide total
    import math
    geo = ps.onp_geo(); wts = {x['seat']: 1.0 for x in C['seats']}
    tgt = sum(x['pr'].get('ONP', 0) for x in C['seats']) / len(C['seats'])
    ob = ps.onp_seat_shares(geo, wts, tgt, 0.96)
    for x in C['seats']:
        if x['seat'] in ob:
            o0 = x['pr'].get('ONP', 0); o1 = ob[x['seat']]; rest = 1 - o0
            x['pr'] = {k: (v / rest * (1 - o1) if k != 'ONP' else o1) for k, v in x['pr'].items()}
pe = json.load(open(os.path.join(ROOT, 'data/analysis/poll_errors.json')))['before_2026']
cov = np.array(pe['cov']) / 1e4   # ALP, COAL, GRN in share units
rng = np.random.default_rng(26); NS = 1200
sd_seat = {'ALP': 0.044, 'LIB': 0.047, 'NAT': 0.047, 'GRN': 0.025, 'IND': 0.03, 'OTH': 0.02}
def draw():
    if model == 'original':
        return {g: rng.normal(0, 0.025) for g in ('ALP', 'COAL', 'GRN', 'ONP')}
    z = rng.multivariate_normal(np.zeros(3), cov); o = rng.normal(0, 0.011)
    if model in ('fat', 'fat_bias', 'regional', 'regional_b96'):
        k = np.sqrt(4 / rng.chisquare(4)) * np.sqrt(2 / 4)   # t4, scaled to the same variance
        z = z * k; o = o * k
    s = dict(zip(('ALP', 'COAL', 'GRN'), z)); s['ONP'] = o - (0.010 if model in ('fat_bias', 'regional', 'regional_b96') else 0.0)
    return s
totals = {g: [] for g in ('ALP', 'COAL', 'GRN', 'ONP', 'IND')}
for _ in range(NS):
    shift = draw(); tot = {}
    reff = {r: {p: rng.normal(0, RSD[p]) for p in RSD} for r in REGS} if model.startswith('regional') else {}
    Wd = W
    if model == 'regional_flows':
        zt = rng.normal(0, 0.5); Wd = {f: dict(t) for f, t in W.items()}
        for f, t in Wd.items():
            if f not in ('LIB', 'NAT', 'ONP') and 'ONP' in t: t['ONP'] = t['ONP'] * np.exp(-zt)
    for x in C['seats']:
        pr = dict(x['pr']); base_coal = sum(v for k, v in pr.items() if G(k) == 'COAL') or 1e-9; re_ = reff.get(REG.get(x['seat']), {})
        for g in list(pr):
            Gg = G(g); sd = 0.31 * pr[g] if g == 'ONP' else sd_seat.get(g, 0.02)
            pr[g] = max(0.0, pr[g] + (shift.get(Gg, 0) + re_.get(Gg, 0)) * (pr[g] / base_coal if Gg == 'COAL' else 1) + rng.normal(0, sd))
        f = G(ps.count(pr, Wd)[0]); tot[f] = tot.get(f, 0) + 1
    for g in totals: totals[g].append(tot.get(g, 0))
actual = {'COAL': 74, 'GRN': 9, 'ALP': 3, 'ONP': 2, 'IND': 0}
res = {g: {'median': int(np.median(v)), 'p10': int(np.percentile(v, 10)), 'p90': int(np.percentile(v, 90)), 'p2_5': int(np.percentile(v, 2.5)), 'p97_5': int(np.percentile(v, 97.5)),
           'actual': actual[g], 'actual_percentile': round(float(np.mean(np.array(v) <= actual[g])), 3)} for g, v in totals.items()}
allr = json.load(open(OUT)) if os.path.exists(OUT) else {}
allr[model] = res; allr['_note'] = __doc__.split('\n\n')[0]; json.dump(allr, open(OUT, 'w'), indent=1)
print(model, {g: (r['median'], f"80% {r['p10']}-{r['p90']}", f"95% {r['p2_5']}-{r['p97_5']}", 'actual', r['actual'], 'pct', r['actual_percentile']) for g, r in res.items() if g in ('COAL', 'ALP', 'ONP')})
