"""After a build: every located state booth should sit inside (or within a few km of) its own district. Name-only venue
matches can land a booth in the wrong place entirely (Mitchell, Dec 2026). Lists booths more than 2 km outside; exits 1
if any is more than 10 km outside. Usage: python3 tools/check_booth_locations.py [site/data]"""
import json, gzip, sys
from shapely.geometry import shape, Point
from shapely.prepared import prep
D = sys.argv[1] if len(sys.argv) > 1 else 'site/data'
SET = {'vic1999': '1991', 'vic2002': '2001', 'vic2006': '2001', 'vic2010': '2001', 'vic2014': '2013', 'vic2018': '2013', 'vic2022': '2022', 'vic2023n': '2022'}
polys = {}
for y in set(SET.values()):
    for f in json.load(gzip.open(f'{D}/boundary_vic_la_{y}.geojson.gz'))['features']:
        g = shape(f['geometry']); polys[(y, f['properties']['contest_id'])] = (prep(g), g)
B = json.load(gzip.open(f'{D}/booths.json.gz'))
far = []
for e, cid, bid, name, typ, v, lat, lon, src in B['rows']:
    k = (SET.get(e), cid)
    if lat is None or typ != 'ordinary' or k not in polys:
        continue
    pr, g = polys[k]; p = Point(lon, lat)
    if not pr.contains(p):
        d = g.distance(p) * 100   # degrees -> roughly km at this latitude
        if d > 2:
            far.append((round(d, 1), e, cid, name, v, src))
for x in sorted(far, reverse=True):
    print(x)
bad = [x for x in far if x[0] > 10]
print(f'{len(far)} booths more than 2 km outside their district; {len(bad)} more than 10 km')
sys.exit(1 if bad else 0)
