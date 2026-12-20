"""The pre-election outlook code (src.primary_swings.outlook_2026, rules and flows as of commit bcd4b8ef) rerun with the final
polls (mode final) or with the true 2026 statewide primaries (mode perfect), to separate poll error from model error.
Usage: python3 tools/score_outlook_true_primaries_2026.py final|perfect"""
import sys, os, json, sqlite3, subprocess
R = os.environ['HOME'] + '/mnt/Election Analyser'; sys.path.insert(0, R); os.chdir(R)
import src.primary_swings as ps
c = sqlite3.connect('file:data/elections.sqlite?mode=ro', uri=True)
fin = json.loads(subprocess.check_output(['git', 'show', 'bcd4b8ef:data/analysis/primary_swings.json']))
flows = json.loads(subprocess.check_output(['git', 'show', 'bcd4b8ef:site/data/pref_flows.json']))
lam = {g: fin['rules'][g]['lambda'] for g in ps.GROUPS + ['MINOR']}
import numpy as np
lam_onp = min(1.0, max(0.0, float(np.mean([v['lambda'] for v in fin['onp_senate'].values()]))))
e22, avg, n, last = ps.polls_now()
actual = {'ALP': 17.9, 'COAL': 35.5, 'GRN': 15.0, 'ONP': 20.5}
rest = 100 - sum(actual.values()); r22 = e22['IND'] / (e22['IND'] + e22['OTH'])
mode = sys.argv[1]
if mode == 'perfect':
    target = dict(actual, IND=rest * r22, OTH=rest * (1 - r22))
    ps.polls_now = lambda: (e22, target, n, last)
o = ps.outlook_2026(c, lam, lam_onp, flows)
G = lambda p: 'COAL' if p in ('LIB', 'NAT', 'LCP') else p
name = {cid: nm for cid, nm in c.execute("select contest_id, contest_name from contests where election_id='vic2026'")}
win = {name[cid]: G(ps.g7(p)) for cid, p in c.execute("select contest_id, party from candidates where election_id='vic2026' and elected=1")}
right = sum(win.get(r['seat']) == G(r['winner']) for r in o['seats'])
tp = sum(win.get(r['seat']) == G(r.get('two_party_winner')) for r in o['seats'] if r.get('two_party_winner'))
from collections import Counter
print(mode, 'polls', {k: round(v, 1) for k, v in (target if mode == 'perfect' else avg).items()}, 'winners right', right, '/', len(o['seats']), 'seats', o['winners'], 'pendulum right', tp, o.get('two_party_seats'))
print(' misses', Counter((G(r['winner']), win.get(r['seat'])) for r in o['seats'] if win.get(r['seat']) != G(r['winner'])).most_common())
json.dump({'mode': mode, 'winners_right': right, 'seats': o['winners'], 'pendulum_right': tp}, open(os.environ['HOME'] + f'/perfect_{mode}.json', 'w'))
