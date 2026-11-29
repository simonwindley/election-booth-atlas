import csv, json, collections
D = '/tmp/claude-0/sp/eba/data/fed2025/'
C = {r['contest_id']: r['contest_name'] for r in csv.DictReader(open(D + 'contests.csv'))}
K = {r['candidate_id']: r for r in csv.DictReader(open(D + 'candidates.csv'))}
F = lambda p: 'COAL' if p in ('LIB', 'NAT', 'LNP', 'CLP') else p if p in ('ALP','GRN','ONP','VSP','IND','LCP','FFP','AJP') else 'OTH'
fp = collections.defaultdict(collections.Counter); tcp = collections.defaultdict(collections.Counter)
for r in csv.DictReader(open(D + 'fp_votes.csv')):
    if r['candidate_id'] in K: fp[r['contest_id']][F(K[r['candidate_id']]['party'])] += int(r['votes'] or 0)
for r in csv.DictReader(open(D + 'tcp_votes.csv')): tcp[r['contest_id']][r['candidate_id']] += int(r['votes'] or 0)
fed = json.load(open('fed/fed_fp.json'))['divisions']; T26 = json.load(open('fed/fed_tcp.json'))
byname = {v.lower(): k for k, v in C.items()}
out = {}
for fid, v in fed.items():
    k = fid if fid in C else byname.get(v['name'].lower())
    f25 = fp[k]; t25 = sum(f25.values()); tc = tcp[k]; tt = sum(tc.values())
    w = max(tc, key=tc.get); l = min(tc, key=tc.get)
    f26 = v['fp']; t26 = sum(f26.values())
    out[fid] = dict(name=v['name'], fp25={p: round(100 * n / t25, 1) for p, n in f25.items()}, fp26={p: round(100 * n / t26, 1) for p, n in f26.items()},
                    tcp25=[[F(K[w]['party']), K[w]['surname'].title(), round(100 * tc[w] / tt, 1)], [F(K[l]['party']), K[l]['surname'].title(), round(100 * tc[l] / tt, 1)]],
                    tcp26=T26[fid]['tcp'], votes26=t26, booth_share=round(v['booth_votes'] / t26, 2))
    print(f"{v['name']:13} 2025 {out[fid]['tcp25'][0][0]:4} {out[fid]['tcp25'][0][2]:5} v {out[fid]['tcp25'][1][0]:4} | 2026 {T26[fid]['tcp'][0][0]:4} {T26[fid]['tcp'][0][1]:5} v {T26[fid]['tcp'][1][0]} | COAL fp {f25['COAL']*100/t25:4.1f}->{out[fid]['fp26'].get('COAL',0):4.1f} ALP {f25['ALP']*100/t25:4.1f}->{out[fid]['fp26'].get('ALP',0):4.1f}")
json.dump(out, open('fed/fed_compare.json', 'w'), indent=1)
w25 = collections.Counter(o['tcp25'][0][0] for o in out.values()); w26 = collections.Counter(o['tcp26'][0][0] for o in out.values())
print('2025', dict(w25), '2026 recut', dict(w26))
s25 = collections.Counter(); s26 = collections.Counter()
for k in fed: 
    for p, n in fp[k if k in C else byname[fed[k]['name'].lower()]].items(): s25[p] += n
    for p, n in fed[k]['fp'].items(): s26[p] += n
print('statewide fp 2025', {p: round(100*n/sum(s25.values()),1) for p,n in s25.most_common()}); print('2026', {p: round(100*n/sum(s26.values()),1) for p,n in s26.most_common()})
