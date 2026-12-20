"""The 2026 flow blend with and without the One Nation adjustment published before the election, run on 2026 first
preferences (src.pref_flows.validate). Run from the project folder: python3 tools/score_onp_adjustment_2026.py"""
import sys, os, json, subprocess
sys.path.insert(0, os.getcwd())
import src.pref_flows as pf
rows, party = pf.load()
cur = json.load(open('site/data/pref_flows.json'))
B = cur['blend_2026']
def summ(W):
    v = pf.validate(W, rows, party, 'vic2026'); e = sorted(abs(x['err']) for x in v)
    return {'contests': len(v), 'pair_right': sum(x['pair_right'] for x in v), 'winner_right': sum(x['winner_right'] for x in v), 'mean_err': round(sum(e) / len(e), 2), 'median_err': round(e[len(e) // 2], 2)}
res = {'blend_2026 (unadjusted)': summ(B['weights']), 'blend_2026 + One Nation adjustment (as published, used on election night)': summ(B['onp_adjusted']['weights'])}
new = json.load(open('site/data/pref_flows.json'))
print(json.dumps(res, indent=1))
json.dump(res, open(os.environ['HOME'] + '/val_adj.json', 'w'))
