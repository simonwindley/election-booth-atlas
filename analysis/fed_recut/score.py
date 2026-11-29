import json, csv, collections, sys
T = json.load(open(sys.argv[1])); D = 'eba/data/fed2022/'
F = lambda p: 'COAL' if p in ('LIB', 'NAT', 'LNP') else p if p in ('ALP', 'GRN', 'ONP', 'VSP', 'IND', 'LCP', 'FFP', 'AJP') else 'OTH'
K = {r['candidate_id']: r for r in csv.DictReader(open(D + 'candidates.csv'))}
tc = collections.defaultdict(collections.Counter)
for r in csv.DictReader(open(D + 'tcp_votes.csv')): tc[r['contest_id']][r['candidate_id']] += int(r['votes'] or 0)
ok = 0; same = []; rows = []
for d, v in T.items():
    act = tc[d]; w = [k for k in act if K[k]['elected'] == '1'][0]; tot = sum(act.values())
    ap = {F(K[k]['party']): 100 * n / tot for k, n in act.items()}
    win = F(K[w]['party']); pw = v['tcp'][0][0]; ok += pw == win
    if set(ap) == {x[0] for x in v['tcp']}: same.append(abs(dict(v['tcp'])[win] - ap[win]))
    rows.append((v['name'], win, round(ap[win], 1), pw, v['tcp'], set(ap) == {x[0] for x in v['tcp']}))
print(f'winners right {ok}/{len(T)}; same final pair in {len(same)}; 2CP error where same pair: mean {sum(same)/len(same):.1f}')
for n, win, a, pw, tcp, sp in sorted(rows):
    if pw != win or not sp: print(f'   {n:13} actual {win} {a} | re-cut {tcp}')
