"""Votes still to come in each lower-house district, by vote type: a simple Python version of the site's expected-vote
anchor, for the upper-house runner. Early: VEC early votes issued, less informal, less early votes counted. Postal:
envelopes returned less those counted, plus 40% of outstanding applications (late returns). Absent and provisional:
shares of enrolment, less those counted."""
from collections import Counter
INF = {'early': 0.0518, 'postal': 0.0297, 'absent': 0.05, 'provisional': 0.05}
ABS, PROV, LATE = 0.021, 0.0022, 0.4


def remaining(la, daily):
    ev = daily['early_voting']['districts']
    out = {}
    for cid, c in la.items():
        cnt = Counter()
        for b in c['booths'].values():
            if b.get('reported'):
                cnt[b['type']] += sum((b.get('fp') or {}).values())
        r = ev.get(cid, {}); days = r.get('days', {})
        early = sum(d.get('early', 0) for d in days.values()); ret = sum(d.get('postal', 0) for d in days.values())
        pva = sum(d.get('pva', 0) for d in days.values())
        enr = c.get('enrolment') or 0
        f = lambda t, n: max(0.0, n * (1 - INF[t]))
        out[cid] = {'early': max(0.0, f('early', early) - cnt['early']),
                    'postal': max(0.0, f('postal', ret) - cnt['postal']) + LATE * f('postal', max(0, pva - ret)),
                    'absent': max(0.0, f('absent', ABS * enr) - cnt['absent']),
                    'provisional': max(0.0, f('provisional', PROV * enr) - cnt['provisional'])}
    return out


if __name__ == '__main__':
    import json, sys
    base = sys.argv[1] if len(sys.argv) > 1 else '/tmp/claude-0/sp/feedtest/data/live/'
    la = json.load(open(base + 'latest.json'))['contests']; daily = json.load(open(base + 'daily.json'))
    R = remaining(la, daily); T = Counter()
    for v in R.values(): T.update(v)
    print({k: round(v) for k, v in T.items()})
    L = json.load(open('/tmp/claude-0/sp/left_2347.json')); T2 = Counter()
    for v in L.values():
        for q in v['pools']: T2[q['t']] += q.get('n') or 0
    print('site 23:47 (n = expected total of type):', {k: round(v) for k, v in T2.items()})
