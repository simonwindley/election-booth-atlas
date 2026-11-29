"""District -> division crosswalk for any pair of boundary sets, on 2021 Census SA1 adult citizens (area shares as src.sa1_weights).
Usage: python3 analysis/fed_recut/build_xwalk2.py vic_la_2013 fed_2018 -> analysis/xwalk_<state set>_<fed set>.json"""
import sys, json, csv, io, zipfile
sys.path.insert(0, '.')
from src.sa1_weights import load_fc, geom, apportion
SS, FS = sys.argv[1:3]
z = zipfile.ZipFile('raw/abs/datapacks/2021_GCP_SA1_for_VIC_short-header.zip')
name = next(n for n in z.namelist() if n.endswith('G01_VIC_SA1.csv')); pop = {}
for r in csv.DictReader(io.TextIOWrapper(z.open(name))):
    tot = float(r['Tot_P_P']); cit = float(r['Australian_citizen_P']) / tot if tot else 0
    pop[r['SA1_CODE_2021']] = max(0.0, (tot - float(r['Age_0_4_yr_P']) - float(r['Age_5_14_yr_P']) - 0.6 * float(r['Age_15_19_yr_P'])) * cit)
sa1 = [(f['properties']['sa1'], geom(f)) for f in load_fc('raw/boundaries/abs/sa1_2021_vic.geojson')['features'] if f.get('geometry') and pop.get(f['properties']['sa1'])]
dist = [(f['properties']['contest_id'], geom(f)) for f in load_fc(f'site/data/boundary_{SS}.geojson.gz')['features'] if f['properties'].get('contest_id')]
fed = [(f['properties']['contest_id'], geom(f)) for f in load_fc(f'site/data/boundary_{FS}.geojson.gz')['features'] if f['properties'].get('contest_id')]
wd, wf = apportion(sa1, dist), apportion(sa1, fed); M = {}
for code, _ in sa1:
    p = pop[code]
    for d, dw in wd.get(code, {}).items():
        for f, fw in wf.get(code, {}).items(): M.setdefault(d, {}); M[d][f] = M[d].get(f, 0) + p * dw * fw
el = {d: sum(v.values()) for d, v in M.items()}
X = {d: {f: round(v / el[d], 5) for f, v in m.items() if v / el[d] >= 0.001} for d, m in M.items()}
json.dump({'method': f'2021 Census SA1 adult citizens x SA1 area shares in {SS} districts and {FS} divisions', 'districts': X, 'electors': {d: round(v) for d, v in el.items()}}, open(f'analysis/xwalk_{SS}_{FS}.json', 'w'))
print(SS, FS, len(X), 'districts', len(fed), 'divisions', round(sum(el.values())), 'electors')
