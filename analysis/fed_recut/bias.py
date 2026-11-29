import json, csv, collections, sys, statistics as st
F = lambda p: 'COAL' if p in ('LIB', 'NAT', 'LNP') else p if p in ('ALP', 'GRN', 'ONP', 'VSP', 'IND', 'LCP', 'FFP', 'AJP') else 'OTH'
for tcpf, fe in [('fed/tcp_vic2022_fed_2021_ind.json', 'fed2022'), ('fed/tcp_vic2018_fed_2018_ind.json', 'fed2019')]:
    T = json.load(open(tcpf)); D = f'eba/data/{fe}/'
    K = {r['candidate_id']: r for r in csv.DictReader(open(D + 'candidates.csv'))}
    tc = collections.defaultdict(collections.Counter)
    for r in csv.DictReader(open(D + 'tcp_votes.csv')): tc[r['contest_id']][r['candidate_id']] += int(r['votes'] or 0)
    err = {}
    for d, v in T.items():
        act = {F(K[k]['party']): n for k, n in tc[d].items()}; tot = sum(act.values())
        if set(act) == {'ALP', 'COAL'} and {x[0] for x in v['tcp']} == {'ALP', 'COAL'}:
            err[v['name']] = dict(v['tcp'])['ALP'] - 100 * act['ALP'] / tot
    b = st.mean(err.values()); 
    right_after = 0; n = 0
    for d, v in T.items():
        act = {F(K[k]['party']): n_ for k, n_ in tc[d].items()}; tot = sum(act.values()); w = max(act, key=act.get)
        if set(act) == {'ALP', 'COAL'} and {x[0] for x in v['tcp']} == {'ALP', 'COAL'}:
            n += 1; alp = dict(v['tcp'])['ALP'] - b; right_after += (('ALP' if alp > 50 else 'COAL') == w)
    print(f"{fe}: Labor v Coalition seats {len(err)}; state re-cut Labor bias {b:+.1f}; error {st.mean(abs(e) for e in err.values()):.1f} -> {st.mean(abs(e - b) for e in err.values()):.1f} after removing the bias; winners right in these seats after: {right_after}/{n}")
