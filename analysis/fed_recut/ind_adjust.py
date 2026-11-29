"""Federal-equivalent step kept after the 2022 test: in divisions held by a sitting federal independent (2025 winners), give the independent
the personal vote the Atlas measures at polling places used at both levels (cross_level ind_fed: taken from Labor and the Coalition).
Usage: python3 ind_adjust.py fed_fp_local.json fed_fp_local_ind.json"""
import json, csv, sys
CL = json.load(open('/mnt/user-data/uploads/Election Analyser/data/analysis/cross_level.json'))['split_tickets']
xi = {p: CL[p]['pooled']['ind_fed']['pts'] for p in ('ALP', 'COAL')}
K = list(csv.DictReader(open('/tmp/claude-0/sp/eba/data/fed2025/candidates.csv')))
sit = {r['contest_id'] for r in K if r['elected'] == '1' and r['party'] == 'IND'}
R = json.load(open(sys.argv[1]))
for f in sit:
    v = R['divisions'][f]; tot = sum(v['fp'].values()); sh = {p: 100 * n / tot for p, n in v['fp'].items()}
    sh['ALP'] = max(0, sh.get('ALP', 0) - xi['ALP']); sh['COAL'] = max(0, sh.get('COAL', 0) - xi['COAL']); sh['IND'] = sh.get('IND', 0) + xi['ALP'] + xi['COAL']
    v['fp'] = {p: round(x * tot / 100) for p, x in sh.items()}
R['adjusted'] = 'sitting federal independents'; json.dump(R, open(sys.argv[2], 'w')); print('independent adjustment:', sorted(R['divisions'][f]['name'] for f in sit))
