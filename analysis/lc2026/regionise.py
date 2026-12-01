"""Assign each Senate ballot row to a 2022-boundary Victorian upper-house region.

Polling places and pre-poll centres: their location (the site's federal booth table) inside a region boundary.
Postal, absent, declaration pre-poll and mobile teams: the region holding most of that division's located ballots.
Output: sen<year>_reg.json.gz {groups, rows: [[region, kind, seq, n]], assign: {...}}.
"""
import json, gzip, sys, collections, re
from shapely.geometry import shape, Point
from shapely.prepared import prep

SITE = '/tmp/claude-0/sp/eba/site/data/'
fc = json.load(gzip.open(SITE + 'boundary_vic_lc_2022.geojson.gz'))
REG = [(f['properties']['contest_id'], prep(shape(f['geometry']))) for f in fc['features']]
B = json.load(gzip.open(SITE + 'booths.json.gz'))
C = json.load(gzip.open(SITE + 'contests.json.gz'))['rows']
norm = lambda s: re.sub(r'[^a-z0-9]', '', s.lower())


def region_of(lat, lon):
    pt = Point(lon, lat)
    for rid, g in REG:
        if g.contains(pt):
            return rid
    return None


def run(year, eid):
    d = json.load(gzip.open(f'sen{year}.json.gz'))
    divname = {c[1]: c[2] for c in C if c[0] == eid}
    loc = {}
    for r in B['rows']:
        if r[0] != eid or r[6] is None:
            continue
        loc[(norm(divname.get(r[1], '')), norm(r[3]))] = (r[6], r[7])
    # pass 1: located rows
    by_div = collections.defaultdict(collections.Counter)
    assign, miss = {}, collections.Counter()
    for div, vcp, k, s, n in d['rows']:
        key = (norm(div), norm(vcp))
        if key in assign:
            continue
        ll = loc.get(key)
        if ll is None and 'PPVC' in vcp:   # 'Caroline Springs GORTON PPVC' -> the booth table may name it without the division
            ll = next((v for (dv, nm), v in loc.items() if nm == norm(vcp.replace(div.upper(), '')) or nm == norm(vcp)), None)
        assign[key] = region_of(*ll) if ll else None
    for div, vcp, k, s, n in d['rows']:
        rid = assign[(norm(div), norm(vcp))]
        if rid:
            by_div[norm(div)][rid] += n
        else:
            miss[vcp.split(' ')[0] if vcp.split(' ')[0].isupper() else 'unlocated booth'] += n
    div_region = {dv: c.most_common(1)[0][0] for dv, c in by_div.items()}
    out = collections.Counter()
    tot = collections.Counter()
    for div, vcp, k, s, n in d['rows']:
        rid = assign[(norm(div), norm(vcp))] or div_region.get(norm(div))
        out[(rid, k, s)] += n
        tot['located' if assign[(norm(div), norm(vcp))] else 'by division'] += n
    rows = [[r, k, s, n] for (r, k, s), n in out.items()]
    json.dump({'year': year, 'groups': d['groups'], 'rows': rows}, gzip.open(f'sen{year}_reg.json.gz', 'wt'))
    by_r = collections.Counter()
    for r, k, s, n in rows:
        by_r[r] += n
    print(year, dict(tot), 'not located:', dict(miss.most_common(8)))
    print('  by region:', {k: v for k, v in sorted(by_r.items(), key=lambda x: str(x[0]))})


if __name__ == '__main__':
    run('2022', 'fed2022')
    run('2025', 'fed2025')
