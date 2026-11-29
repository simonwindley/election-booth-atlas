"""Re-cut a past Victorian state election onto a set of federal divisions, same method as fedmap2 'local'.
Usage: python3 recut_hist.py vic2022 fed_2021 xwalk_vicla2022_fed_2021.json -> fed_fp_vic2022_fed_2021.json"""
import json, gzip, csv, collections, sys
from shapely.geometry import shape, Point
from shapely.prepared import prep
EID, SET, XW = sys.argv[1:4]
E = '/tmp/claude-0/sp/eba/'
X = json.load(open(XW))['districts']
DIV = {f['properties']['contest_id']: (f['properties']['name'], prep(shape(f['geometry']))) for f in json.load(gzip.open(f'{E}site/data/boundary_{SET}.geojson.gz'))['features']}
G = json.load(gzip.open(E + 'site/data/booths.json.gz')); GC = G['cols']; geo = {}
for r in G['rows']:
    d = dict(zip(GC, r))
    if d['election_id'] == EID and d['lat']: geo[d['booth_id']] = (d['lon'], d['lat'])
F = lambda p: 'COAL' if p in ('LIB', 'NAT') else p if p in ('ALP', 'GRN', 'ONP', 'VSP', 'IND', 'LCP', 'FFP', 'AJP') else 'OTH'
C = {r['candidate_id']: (r['contest_id'], F(r['party'])) for r in csv.DictReader(open(f'{E}data/{EID}/candidates.csv'))}
BT = {r['booth_id']: (r['contest_id'], r['booth_type']) for r in csv.DictReader(open(f'{E}data/{EID}/booths.csv'))}
votes = collections.defaultdict(lambda: collections.defaultdict(collections.Counter))   # district -> booth -> party
for r in csv.DictReader(open(f'{E}data/{EID}/fp_votes.csv')):
    if r['candidate_id'] in C: votes[C[r['candidate_id']][0]][r['booth_id']][C[r['candidate_id']][1]] += int(r['votes'] or 0)
cache = {}
def locate(bid):
    if bid not in cache: pt = Point(*geo[bid]); cache[bid] = next((k for k, (_, pg) in DIV.items() if pg.contains(pt)), None)
    return cache[bid]
fp = collections.defaultdict(collections.Counter); src = collections.defaultdict(collections.Counter); MINB = 300
for cid, booths in votes.items():
    xs = {d: s for d, s in X.get(cid, {}).items() if s > 0}
    Bf = collections.defaultdict(collections.Counter); Bd = collections.Counter(); T = collections.defaultdict(collections.Counter)
    for bid, pv in booths.items():
        ty = BT.get(bid, (cid, 'ordinary'))[1]
        if ty == 'all_votes' or not sum(pv.values()): continue
        hit = locate(bid) if (ty == 'ordinary' and bid in geo) else None
        if hit:
            for p, v in pv.items(): fp[hit][p] += v; Bf[hit][p] += v; Bd[p] += v
            src[hit]['booth'] += sum(pv.values())
        else:
            for p, v in pv.items(): T[ty if ty != 'ordinary' else 'unplaced'][p] += v
    bd = sum(Bd.values())
    for ty, Tt in T.items():
        tt = sum(Tt.values()); parties = list(Tt)
        vol = {d: tt * s / sum(xs.values()) for d, s in xs.items()}
        ratio = {p: (Tt[p] / tt) / (Bd[p] / bd) if bd and Bd[p] else 1.0 for p in parties}
        cell = {}
        for d in xs:
            bf = sum(Bf[d].values())
            base = {p: (Bf[d][p] / bf if bf >= MINB else (Bd[p] / bd if bd else Tt[p] / tt)) for p in parties}
            m = {p: base[p] * (1 if ty == 'unplaced' else ratio[p]) for p in parties}; s = sum(m.values()) or 1
            for p in parties: cell[(d, p)] = vol[d] * m[p] / s
        for _ in range(50):
            for p in parties:
                s = sum(cell[(d, p)] for d in xs)
                if s:
                    for d in xs: cell[(d, p)] *= Tt[p] / s
            for d in xs:
                s = sum(cell[(d, p)] for p in parties)
                if s:
                    for p in parties: cell[(d, p)] *= vol[d] / s
        for d in xs:
            for p in parties: fp[d][p] += cell[(d, p)]
            src[d]['shared'] += vol[d]
out = {d: dict(name=DIV[d][0] if d in DIV else d, fp={p: round(v) for p, v in c.most_common()}, booth_votes=round(src[d]['booth']), shared_votes=round(src[d]['shared'])) for d, c in fp.items()}
json.dump(dict(feed=EID, method='local', divisions=out), open(f'fed_fp_{EID}_{SET}.json', 'w'))
print(EID, SET, len(out), 'divisions', round(sum(sum(v['fp'].values()) for v in out.values())), 'votes; booths placed', sum(1 for v in cache.values() if v))
