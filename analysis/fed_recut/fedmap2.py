"""2026 Victorian state first preferences re-cut onto the 2024 federal divisions, two ways of sharing out votes with no place.
  pop:   each district's early/postal/absent/unplaced votes split by where its adult citizens live (2021 Census), district-wide party mix in every piece (the first version).
  local: same volumes, but each piece's party mix = the party mix of the election-day booths in that piece, shifted by the district's own
         difference between that vote type and its election-day booths; raked so each district's party totals are kept exactly.
Usage: python3 fedmap2.py pop|local  -> fed_fp_<method>.json"""
import json, gzip, collections, sys
from shapely.geometry import shape, Point
from shapely.prepared import prep
METHOD = sys.argv[1] if len(sys.argv) > 1 else 'local'
E = '/tmp/claude-0/sp/eba/'
L = json.load(open('/mnt/user-data/uploads/Election Analyser/site/data/live/latest.json'))
X = json.load(open('/mnt/user-data/uploads/Election Analyser/analysis/xwalk_vicla2022_fed2024.json'))['districts']
FE = json.load(gzip.open(E + 'site/data/boundary_fed_2024.geojson.gz'))['features']
DIV = {f['properties']['contest_id']: (f['properties']['name'], prep(shape(f['geometry']))) for f in FE}
NAME = {k: v[0] for k, v in DIV.items()}
geo = {}
G = json.load(gzip.open(E + 'site/data/booths.json.gz')); GC = G['cols']
for r in G['rows']:
    d = dict(zip(GC, r))
    if d['election_id'] == 'vic2022' and d['lat']: geo[d['booth_id']] = (d['lon'], d['lat'])
for k, v in json.load(open(E + 'site/data/booth_geo_2026.json'))['booths'].items(): geo.setdefault(k, (v[1], v[0]))
F = lambda p: 'COAL' if p in ('LIB', 'NAT') else p if p in ('ALP', 'GRN', 'ONP', 'VSP', 'IND', 'LCP', 'FFP', 'AJP') else 'OTH'
cache = {}
def locate(bid):
    if bid not in cache:
        pt = Point(*geo[bid]); cache[bid] = next((k for k, (_, pg) in DIV.items() if pg.contains(pt)), None)
    return cache[bid]
fp = collections.defaultdict(collections.Counter); src = collections.defaultdict(collections.Counter)
MINB = 300   # a piece needs this many election-day booth votes to have its own mix
for cid, c in L['contests'].items():
    pm = {k['candidate_id']: F(k['party']) for k in c['candidates']}
    xs = {d: s for d, s in X.get(cid, {}).items() if s > 0}
    Bf = collections.defaultdict(collections.Counter); Bd = collections.Counter(); T = collections.defaultdict(collections.Counter)
    for bid, b in c['booths'].items():
        if not b['fp']: continue
        hit = locate(bid) if (b['type'] == 'ordinary' and bid in geo) else None
        if hit:
            for k, v in b['fp'].items(): fp[hit][pm[k]] += v; Bf[hit][pm[k]] += v; Bd[pm[k]] += v
            src[hit]['booth'] += sum(b['fp'].values())
        else:
            ty = b['type'] if b['type'] != 'ordinary' else 'unplaced'
            for k, v in b['fp'].items(): T[ty][pm[k]] += v
    bd = sum(Bd.values())
    for ty, Tt in T.items():
        tt = sum(Tt.values())
        if not tt: continue
        parties = list(Tt)
        vol = {d: tt * s / sum(xs.values()) for d, s in xs.items()}
        if METHOD == 'pop' or not bd:
            mix = {d: {p: Tt[p] / tt for p in parties} for d in xs}
        else:
            ratio = {p: (Tt[p] / tt) / (Bd[p] / bd) if Bd[p] else 1.0 for p in parties}
            mix = {}
            for d in xs:
                bf = sum(Bf[d].values())
                if ty == 'unplaced' or bf < MINB: base = {p: (Bf[d][p] / bf if bf >= MINB else Bd[p] / bd) for p in parties}
                else: base = {p: Bf[d][p] / bf for p in parties}
                m = {p: base[p] * (1 if ty == 'unplaced' else ratio[p]) for p in parties}
                if sum(m.values()) == 0: m = {p: Tt[p] / tt for p in parties}
                s = sum(m.values()); mix[d] = {p: v / s for p, v in m.items()}
            # rake: keep each piece's volume and the district's party totals for this vote type
            cell = {(d, p): vol[d] * mix[d][p] for d in xs for p in parties}
            for _ in range(50):
                for p in parties:
                    s = sum(cell[(d, p)] for d in xs)
                    if s: 
                        for d in xs: cell[(d, p)] *= Tt[p] / s
                for d in xs:
                    s = sum(cell[(d, p)] for p in parties)
                    if s:
                        for p in parties: cell[(d, p)] *= vol[d] / s
            mix = {d: {p: cell[(d, p)] / vol[d] if vol[d] else 0 for p in parties} for d in xs}
        for d in xs:
            for p in parties: fp[d][p] += vol[d] * mix[d][p]
            src[d]['shared'] += vol[d]
out = {d: dict(name=NAME.get(d, d), fp={p: round(v) for p, v in cnt.most_common()}, booth_votes=round(src[d]['booth']), shared_votes=round(src[d]['shared'])) for d, cnt in fp.items()}
json.dump(dict(feed=L['fetched_at'], method=METHOD, divisions=out), open(f'/tmp/claude-0/sp/fed/fed_fp_{METHOD}.json', 'w'))
tot = sum(sum(v['fp'].values()) for v in out.values()); print(METHOD, 'divisions', len(out), 'votes', round(tot))
