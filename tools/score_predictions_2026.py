"""Score the Atlas's pre-election 2026 predictions against the result, each from the version committed before it could
see any results (git history), and each against the test it set itself where it set one.

  outlook    data/analysis/primary_swings.json outlook_2026: 9 Nov (polls to 7 Nov, commit 9ba15516) and the final-polls
             run (polls to 26 Nov, commit bcd4b8ef)
  economy    data/analysis/econ_prediction_2026.json (sealed 10 Nov, commit c6437783, sha256 checked)
  members    data/analysis/member_effects.json outlook_2026 (commit 73cb4740): expected personal-vote points by seat
Output analysis/scorecard_2026/scorecard.json
"""
import os, sys, json, csv, sqlite3, subprocess, hashlib, math
from collections import defaultdict, Counter
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from src.primary_swings import seat_fp, shares, g7

def git(c, f):
    return json.loads(subprocess.check_output(['git', 'show', f'{c}:{f}'], cwd=ROOT))

c = sqlite3.connect(os.path.join(ROOT, 'data/elections.sqlite'))
name = {cid: nm for cid, nm in c.execute("select contest_id, contest_name from contests where election_id='vic2026'")}
G = lambda p: 'COAL' if p in ('LIB', 'NAT', 'LCP') else p
win = {name[cid]: G(g7(p)) for cid, p in c.execute("select contest_id, party from candidates where election_id='vic2026' and elected=1")}
fp26 = {s: shares(d, g7) for s, d in seat_fp(c, 'vic2026').items()}
fin = defaultdict(dict)
for r in csv.DictReader(open(os.path.join(ROOT, 'data/vic2026_results/final_pair.csv'))):
    fin[name[r['contest_id']]][r['candidate_id']] = int(r['votes'])
party = {k: G(g7(p)) for k, p in c.execute("select candidate_id, party from candidates where election_id='vic2026'")}
final2 = {s: frozenset(party[k] for k in d) for s, d in fin.items()}
tot = defaultdict(float); T = 0
for s, d in seat_fp(c, 'vic2026').items():
    for p, v in d.items(): tot[G(g7(p))] += v; T += v
state = {p: round(100 * v / T, 1) for p, v in tot.items()}
out = {'actual': {'seats': dict(Counter(win.values())), 'statewide_primaries': state}}

# ---- outlook
def score_outlook(o, label):
    seats = o['seats']; n = len(seats)
    right = sum(win.get(r['seat']) == G(r['winner']) for r in seats)
    f2 = sum(final2.get(r['seat']) == frozenset(G(x) for x in r['final_two']) for r in seats if r['seat'] in final2)
    tp = sum(win.get(r['seat']) == G(r.get('two_party_winner')) for r in seats if r.get('two_party_winner'))
    brier = []; ll = []
    for r in seats:
        pw = {}; a = win.get(r['seat'])
        for k, v in (r.get('p_win') or {}).items(): pw[G(k)] = pw.get(G(k), 0) + v
        if pw and a:
            brier.append(sum((pw.get(k, 0) - (k == a)) ** 2 for k in set(pw) | {a}))
            ll.append(-math.log(max(1e-3, pw.get(a, 0))))
    mae = defaultdict(list)
    for r in seats:
        a = fp26.get(r['seat'])
        if not a: continue
        pr = defaultdict(float); ac = defaultdict(float)
        for k, v in r['primaries'].items(): pr[G(k)] += v
        for k, v in a.items(): ac[G(k)] += v
        for k in ('ALP', 'COAL', 'GRN', 'ONP'):
            mae[k].append(100 * (pr[k] - ac[k]))
    # calibration of p_win: bins of the winner's stated probability
    cal = defaultdict(lambda: [0, 0])
    for r in seats:
        pw = {}
        for k, v in (r.get('p_win') or {}).items(): pw[G(k)] = pw.get(G(k), 0) + v
        for k, p in pw.items():
            b = min(4, int(p * 5)); cal[b][0] += 1; cal[b][1] += win.get(r['seat']) == k
    miss = Counter((G(r['winner']), win.get(r['seat'])) for r in seats if win.get(r['seat']) != G(r['winner']))
    sim = o.get('simulated_seats', {})
    inrange = {p: (sim[p]['lo'] <= out['actual']['seats'].get(p, 0) <= sim[p]['hi']) for p in sim}
    res = {'label': label, 'polls_to': o.get('polls_to'), 'polls': o.get('polls'), 'seats_called': o['winners'], 'seats': n,
           'winner_right': right, 'final_two_right': f2, 'two_party_pendulum_right': tp,
           'brier_mean': round(float(np.mean(brier)), 3), 'log_loss_mean': round(float(np.mean(ll)), 3),
           'primaries_bias_pts': {k: round(float(np.mean(v)), 2) for k, v in mae.items()},
           'primaries_mae_pts': {k: round(float(np.mean(np.abs(v))), 2) for k, v in mae.items()},
           'simulated_range': sim, 'actual_in_simulated_range': inrange,
           'calibration': {f'{20*b}-{20*b+20}%': {'n': v[0], 'won': v[1], 'rate': round(v[1] / v[0], 2) if v[0] else None} for b, v in sorted(cal.items())},
           'misses_by_pair': {f'{a}->{b}': k for (a, b), k in miss.most_common()}}
    print(f"\n== outlook {label} (polls to {res['polls_to']}): winners {right}/{n}, final two {f2}, pendulum {tp}; seats called {o['winners']} v actual {out['actual']['seats']}")
    print('   simulated ranges contain actual:', inrange)
    print('   primaries bias (pred-actual):', res['primaries_bias_pts'], ' MAE:', res['primaries_mae_pts'])
    print('   brier', res['brier_mean'], 'calibration', res['calibration'])
    print('   misses', res['misses_by_pair'])
    return res
out['outlook_9nov'] = score_outlook(git('9ba15516', 'data/analysis/primary_swings.json')['outlook_2026'], '9 Nov, polls to 7 Nov')
out['outlook_final'] = score_outlook(git('bcd4b8ef', 'data/analysis/primary_swings.json')['outlook_2026'], 'final polls, to 26 Nov')
pol = out['outlook_final']['polls']
out['polls_error_final'] = {k: round(pol.get(k, 0) - state.get(k, 0), 1) for k in pol}
print('\nfinal polls minus result:', out['polls_error_final'])

# ---- economy (sealed)
e = git('c6437783', 'data/analysis/econ_prediction_2026.json')
h = hashlib.sha256(json.dumps(e['predictions'], sort_keys=True).encode()).hexdigest()
rows = []
sw = {}
for e_ in ('vic2022', 'vic2026'):
    for cid, v, t in c.execute("""select b.contest_id, sum(case when k.party in ('LIB','NAT','LCP') then f.votes else 0 end), sum(f.votes)
        from fp_votes f join booths b on b.election_id=f.election_id and b.booth_id=f.booth_id
        left join candidates k on k.election_id=f.election_id and k.candidate_id=f.candidate_id
        where f.election_id=? and b.booth_type='ordinary' and f.candidate_id<>'INFORMAL' group by 1""", (e_,)):
        sw.setdefault(cid, {})[e_] = 100 * v / t
for p in e['predictions']:
    s = sw.get(p['contest_id'], {})
    if 'vic2022' in s and 'vic2026' in s:
        rows.append((s['vic2026'] - s['vic2022'], p['coalition_vs_state_pts'], p['unemployment_rate_2016']))
y = np.array([r[0] for r in rows]); y = y - y.mean(); x = np.array([r[1] for r in rows]); u = np.array([r[2] for r in rows])
X = np.column_stack([np.ones(len(y)), x, u]); b, *_ = np.linalg.lstsq(X, y, rcond=None); res_ = y - X @ b
s2 = res_ @ res_ / (len(y) - 3); se = np.sqrt(np.diag(s2 * np.linalg.inv(X.T @ X)))
from math import erf
tval = b[1] / se[1]
try:
    from scipy import stats; p1 = float(1 - stats.t.cdf(tval, len(y) - 3))
except Exception:
    p1 = 0.5 * (1 - erf(tval / math.sqrt(2)))
out['economy'] = {'sha256_stored': e['sha256'], 'sha256_now': h, 'districts': len(rows), 'coef': round(float(b[1]), 3), 'se': round(float(se[1]), 3), 't': round(float(tval), 2),
                  'p_one_sided': round(p1, 3), 'passes': bool(b[1] > 0 and p1 < 0.05), 'correlation': round(float(np.corrcoef(x, y)[0, 1]), 3),
                  'test': e['test']}
print('\n== economy (sealed 10 Nov):', {k: v for k, v in out['economy'].items() if k != 'test'})

# ---- members
mo = git('73cb4740', 'data/analysis/member_effects.json')['outlook_2026']
hist = [r for r in csv.DictReader(open(os.path.join(ROOT, 'data/analysis/member_history.csv'))) if r['to'] == 'vic2026' and r['level'] == 'state']
base = defaultdict(list)
for r in hist:
    if r['category'] == 'veteran' and r['change']: base[r['party']].append(float(r['change']))
bmean = {p: float(np.mean(v)) for p, v in base.items()}
hm = {r['seat']: r for r in hist}
pairs = []; bycat = defaultdict(lambda: {'pred': [], 'act': []}); cat_change = []
for o in mo:
    r = hm.get(o['seat'])
    if not r or not r['change'] or not r['category'] or r['party'] not in bmean: continue   # '' = tenure unknown
    act = 100 * (float(r['change']) - bmean[r['party']]) if abs(float(r['change'])) < 1.5 else float(r['change']) - bmean[r['party']]
    cat = r['category'] or o['category']
    pairs.append((o['expected_pts'], act, o['category'], cat))
    bycat[o['category']]['pred'].append(o['expected_pts']); bycat[o['category']]['act'].append(act)
    cat_change.append((o['seat'], o['category'], cat))
changed = [(s, a, b_) for s, a, b_ in cat_change if a != b_]
out['members'] = {'seats': len(pairs), 'baseline': 'each seat\'s party first-preference change minus the mean change in that party\'s seats with a veteran member standing again (as in member_effects)',
                  'by_predicted_category': {k: {'n': len(v['pred']), 'predicted_pts': round(float(np.mean(v['pred'])), 2), 'actual_pts': round(float(np.mean(v['act'])), 2)} for k, v in bycat.items()},
                  'correlation_seat': round(float(np.corrcoef([p[0] for p in pairs], [p[1] for p in pairs])[0, 1]), 3) if len(pairs) > 3 else None,
                  'category_changed_after_prediction': [{'seat': s, 'predicted': a, 'actual': b_} for s, a, b_ in changed]}
print('\n== members:', json.dumps(out['members'], indent=0)[:1500])
json.dump(out, open(os.path.join(ROOT, 'analysis/scorecard_2026/scorecard.json'), 'w'), indent=1)
