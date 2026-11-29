"""District -> federal division crosswalk for the re-cut: share of each 2022 Victorian district's electors living in each division.
Electors ~ 2021 Census SA1 adult citizens (Tot - 0-14 - 0.6 x 15-19, x citizen share); SA1 -> district from raw/abs/sa1_weights_2021.json ('d'),
SA1 -> division by area share (as src.sa1_weights). Usage: python3 analysis/fed_recut/build_xwalk.py fed_2021  -> analysis/xwalk_vicla2022_<set>.json"""
import sys, os, json, csv, io, zipfile
sys.path.insert(0, '.')
from src.sa1_weights import load_fc, geom, apportion
SET = sys.argv[1]
W = json.load(open('raw/abs/sa1_weights_2021.json'))['sa1']
z = zipfile.ZipFile('raw/abs/datapacks/2021_GCP_SA1_for_VIC_short-header.zip')
name = next(n for n in z.namelist() if n.endswith('G01_VIC_SA1.csv'))
pop = {}
for r in csv.DictReader(io.TextIOWrapper(z.open(name))):
    tot = float(r['Tot_P_P']); kids = float(r['Age_0_4_yr_P']) + float(r['Age_5_14_yr_P']); teen = float(r['Age_15_19_yr_P'])
    cit = float(r['Australian_citizen_P']) / tot if tot else 0
    pop[r['SA1_CODE_2021']] = max(0.0, (tot - kids - 0.6 * teen) * cit)
sa1 = [(f['properties']['sa1'], geom(f)) for f in load_fc('raw/boundaries/abs/sa1_2021_vic.geojson')['features'] if f.get('geometry') and f['properties']['sa1'] in W]
fed = [(f['properties']['contest_id'], geom(f)) for f in load_fc(f'site/data/boundary_{SET}.geojson.gz')['features'] if f['properties'].get('contest_id')]
wf = apportion(sa1, fed)
M = {}
for code, w in W.items():
    p = pop.get(code, 0)
    if not p or code not in wf: continue
    for d, dw in w['d'].items():
        for f, fw in wf[code].items(): M.setdefault(d, {}); M[d][f] = M[d].get(f, 0) + p * dw * fw
el = {d: sum(v.values()) for d, v in M.items()}
X = {d: {f: round(v / el[d], 5) for f, v in m.items() if v / el[d] >= 0.001} for d, m in M.items()}
json.dump({'method': f'2021 Census SA1 adult citizens x SA1 area shares in 2022 Vic districts and {SET} divisions', 'districts': X, 'electors': {d: round(v) for d, v in el.items()}}, open(f'analysis/xwalk_vicla2022_{SET}.json', 'w'))
print(SET, len(X), 'districts', round(sum(el.values())), 'electors', len(fed), 'divisions')
