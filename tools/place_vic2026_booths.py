"""Place the 2026 election-day booths that earlier runs of the venue matcher never saw, without moving any booth
already placed.

1. Venue matches: a scratch run of src.match_venues over every state election's booths plus data/vic2026_results
   (output dir given as argv[1]). Only booths not already in data/venues/vec_booth_venue.csv are added, and only
   exact matches (exact_unique / exact_cluster / exact_nearest); the scratch run's venue ids are translated to this
   folder's ids by premises and coordinates (ids are not stable between runs).
2. The rest: the VEC's 2026 venue list as matched for election night (site/data/booth_geo_2026.json) where it has a
   real position (flags p, f, a); postcode-centre positions (x) are left unplaced. Written to
   data/venues/geocoded_vic2026.csv, which build_db reads alongside geocoded.csv.
Backups: data/venues/vec_booth_venue_pre_vic2026_20261219.csv.
Usage: python3 tools/place_vic2026_booths.py <scratch match_venues output dir>   (from the project root)"""
import sys, os, json, shutil
import pandas as pd

scratch = sys.argv[1]
V = 'data/venues/vec_booth_venue.csv'
old = pd.read_csv(V); venues = pd.read_csv('data/venues/venues.csv')
new = pd.read_csv(os.path.join(scratch, 'vec_booth_venue.csv')); vs = pd.read_csv(os.path.join(scratch, 'venues.csv'))
key = lambda d: d.premises.fillna('').str.lower().str.strip() + '|' + d.lat.round(5).astype(str) + '|' + d.lon.round(5).astype(str)
here = dict(zip(key(venues), venues.venue_id)); there = dict(zip(vs.venue_id, key(vs)))
add = new[~new.booth_id.isin(old.booth_id) & new.booth_id.str.startswith('vic-')].copy()
ok = add.method.isin(['exact_unique', 'exact_cluster', 'exact_nearest'])
add.loc[ok, 'venue_id'] = add.loc[ok, 'venue_id'].map(lambda v: here.get(there.get(v)))
lost = ok & add.venue_id.isna()
add.loc[lost | ~ok, ['venue_id', 'score', 'dist_km']] = None
add.loc[lost | ~ok, 'method'] = 'unmatched'
print(f'new booths: {len(add)}; matched to an existing venue: {int((ok & ~lost).sum())}; venue not found here: {int(lost.sum())}; unmatched or fuzzy: {int((~ok).sum())}')
if not os.path.exists('data/venues/vec_booth_venue_pre_vic2026_20261219.csv'):
    shutil.copy(V, 'data/venues/vec_booth_venue_pre_vic2026_20261219.csv')
pd.concat([old, add[old.columns]], ignore_index=True).to_csv(V, index=False)
# the rest from the VEC's 2026 venue list, where it has a real position
G = json.load(open('site/data/booth_geo_2026.json'))['booths']
rest = add[add.method == 'unmatched'].booth_id
rows = [{'booth_id': b, 'lat': G[b][0], 'lon': G[b][1], 'via': 'vec2026_venues', 'type': G[b][2], 'display_name': '', 'dist_from_district_centroid_km': ''}
        for b in rest if b in G and G[b][2] in ('p', 'f', 'a')]
pd.DataFrame(rows, columns=['booth_id', 'lat', 'lon', 'via', 'type', 'display_name', 'dist_from_district_centroid_km']).to_csv('data/venues/geocoded_vic2026.csv', index=False)
skipped = [b for b in rest if not (b in G and G[b][2] in ('p', 'f', 'a'))]
print(f'placed from the VEC 2026 venue list: {len(rows)}; left unplaced (postcode centre only, or not listed): {len(skipped)}')
