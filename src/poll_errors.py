"""Statewide poll error: how far the final-week poll average missed each party's primary vote, and how the misses move
together, for the outlook's uncertainty (src.primary_swings simulates statewide error from this).

Input  raw/polls/final_polls_history.json (final-week polls and results, Victoria 2014-2026 and federal 2016-2025)
Output data/analysis/poll_errors.json
Usage  python3 -m src.poll_errors
"""
import os, json
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def main():
    H = json.load(open(os.path.join(ROOT, 'raw/polls/final_polls_history.json')))['elections']
    rows = {}
    for e, d in sorted(H.items()):
        avg = {p: float(np.mean([x[1][p] for x in d['polls'] if p in x[1]])) for p in d['result']}
        rows[e] = {'n_polls': len(d['polls']), 'poll_avg': {p: round(v, 2) for p, v in avg.items()}, 'result': d['result'],
                   'error': {p: round(avg[p] - d['result'][p], 2) for p in d['result']}}
    def stats(es):
        E = np.array([[rows[e]['error'][p] for p in ('ALP', 'COAL', 'GRN')] for e in es])
        net = E[:, 0] - E[:, 1]
        return {'elections': es, 'bias': dict(zip(('ALP', 'COAL', 'GRN'), np.round(E.mean(0), 2).tolist())),
                'rms': dict(zip(('ALP', 'COAL', 'GRN'), np.round(np.sqrt((E ** 2).mean(0)), 2).tolist())),
                'corr_ALP_COAL': round(float(np.corrcoef(E[:, 0], E[:, 1])[0, 1]), 2),
                'rms_ALP_minus_COAL': round(float(np.sqrt((net ** 2).mean())), 2),
                'cov': np.round((E.T @ E) / len(es), 2).tolist()}
    es = sorted(rows); pre = [e for e in es if e != 'vic2026']
    onp = [rows[e]['error']['ONP'] for e in es if 'ONP' in rows[e]['error']]
    out = {'by_election': rows, 'all': stats(es), 'before_2026': stats(pre),
           'onp': {'elections': [e for e in es if 'ONP' in rows[e]['error']], 'errors': onp, 'bias': round(float(np.mean(onp)), 2), 'rms': round(float(np.sqrt(np.mean(np.square(onp)))), 2)},
           'outlook_assumed': {'sd_per_party': 2.5, 'independent': True, 'implied_rms_ALP_minus_COAL': round(2.5 * 2 ** 0.5, 2)},
           'order': ['ALP', 'COAL', 'GRN']}
    json.dump(out, open(os.path.join(ROOT, 'data/analysis/poll_errors.json'), 'w'), indent=1)
    for e in es: print(e, rows[e]['error'])
    for k in ('before_2026', 'all'): print(k, {x: out[k][x] for x in ('bias', 'rms', 'corr_ALP_COAL', 'rms_ALP_minus_COAL')})
    print('ONP', out['onp'])

if __name__ == '__main__':
    main()
