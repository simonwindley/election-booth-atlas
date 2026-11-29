"""2026 Victorian state first preferences re-cut onto the 2024 federal divisions.
Election-day booths: point-in-polygon into the 2024 divisions (booths without a location: shared by the district's elector crosswalk).
Early, postal, absent and other district-wide votes: shared by each district's elector crosswalk (2021 Census SA1 adult citizens).
Output fed_fp.json: per division, party first preferences and how much came from booths v shares."""
import json, gzip, collections
from shapely.geometry import shape, Point
from shapely.prepared import prep
E = '/tmp/claude-0/sp/eba/'
L = json.load(open('/mnt/user-data/uploads/Election Analyser/site/data/live/latest.json'))
X = json.load(open('/mnt/user-data/uploads/Election Analyser/analysis/xwalk_vicla2022_fed2024.json'))['districts']
FE = json.load(gzip.open(E + 'site/data/boundary_fed_2024.geojson.gz'))['features']
DIV = {}
for f in FE:
    p = f['properties']; cid = p.get('contest_id') or p.get('id')
    if cid in {d for v in X.values() for d in v}: DIV[cid] = (p.get('name') or p.get('contest_name') or cid, prep(shape(f['geometry'])))
NAME = {k: v[0] for k, v in DIV.items()}
# booth locations: 2022 venues and 2026 geo
geo = {}
G = json.load(gzip.open(E + 'site/data/booths.json.gz')); GC = G['cols']
for r in G['rows']:
    d = dict(zip(GC, r))
    if d['election_id'] == 'vic2022' and d['lat']: geo[d['booth_id']] = (d['lon'], d['lat'])
for k, v in json.load(open(E + 'site/data/booth_geo_2026.json'))['booths'].items(): geo.setdefault(k, (v[1], v[0]))
F = lambda p: 'COAL' if p in ('LIB', 'NAT') else p if p in ('ALP', 'GRN', 'ONP', 'VSP', 'IND', 'LCP', 'FFP', 'AJP') else 'OTH'
fp = collections.defaultdict(collections.Counter); src = collections.defaultdict(collections.Counter); placed = unplaced = 0
cache = {}
def locate(bid):
    if bid in cache: return cache[bid]
    lon, lat = geo[bid]; pt = Point(lon, lat); hit = None
    for k, (_, pg) in DIV.items():
        if pg.contains(pt): hit = k; break
    cache[bid] = hit; return hit
for cid, c in L['contests'].items():
    pm = {k['candidate_id']: F(k['party']) for k in c['candidates']}
    xs = X.get(cid, {})
    for bid, b in c['booths'].items():
        if not b['fp']: continue
        hit = locate(bid) if (b['type'] == 'ordinary' and bid in geo) else None
        if b['type'] == 'ordinary' and hit:
            placed += 1
            for k, v in b['fp'].items(): fp[hit][pm[k]] += v
            src[hit]['booth'] += sum(b['fp'].values())
        else:
            if b['type'] == 'ordinary': unplaced += 1
            for d, s in xs.items():
                for k, v in b['fp'].items(): fp[d][pm[k]] += v * s
                src[d]['shared'] += sum(b['fp'].values()) * s
print('booths placed', placed, 'unplaced', unplaced, 'divisions', len(fp))
out = {d: dict(name=NAME.get(d, d), fp={p: round(v) for p, v in cnt.most_common()}, booth_votes=round(src[d]['booth']), shared_votes=round(src[d]['shared'])) for d, cnt in fp.items()}
json.dump(dict(feed=L['fetched_at'], divisions=out), open('/tmp/claude-0/sp/fed/fed_fp.json', 'w'))
for d, v in sorted(out.items(), key=lambda x: x[1]['name']):
    T = sum(v['fp'].values()); print(f"{v['name']:16s}", ' '.join(f"{p} {100 * n / T:4.1f}" for p, n in list(v['fp'].items())[:5]), f"| booth {100 * v['booth_votes'] / T:.0f}%")
