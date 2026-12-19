"""Mitchell (Narre Warren North / Berwick) was matched by name alone to the AEC's Wills booth "Mitchell" (St Margaret
Mary's Parish Hall, Brunswick), so the hall carried Narre Warren North's state results 1999-2022, and Brunswick's own
"Mitchell Street" booth (Coburg in 1999) went unplaced. Reported by a reader, 19 Dec 2026.
  - Narre Warren North / Berwick "Mitchell" -> v03168 Thomas Mitchell Primary School, Endeavour Hills (inside the
    district under every boundary set; inferred, not yet confirmed against VEC premises lists)
  - Brunswick / Coburg "Mitchell Street" -> v02726 St Margaret Mary's Parish Hall (the VEC's 2026 venues list puts
    Brunswick's Mitchell Street there)
Writes data/venues/vec_venue_overrides.csv (kept for future match_venues runs), applies it to vec_booth_venue.csv,
and lets build_db treat method 'manual' as located. Then rebuild: build_db, catchments, export_site.
Backups: data/venues/vec_booth_venue_pre_mitchell_20261219.csv, src/build_db_pre_mitchell_20261219.py,
src/match_venues_pre_mitchell_20261219.py."""
import csv, shutil, os
OV = [('vic-berwick-mitchell', 'v03168'), ('vic-narre-warren-north-mitchell', 'v03168'),
      ('vic-brunswick-mitchell-street', 'v02726'), ('vic-coburg-mitchell-street', 'v02726')]
with open('data/venues/vec_venue_overrides.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['booth_id', 'venue_id', 'note'])
    for b, v in OV:
        w.writerow([b, v, 'checked by hand 19 Dec 2026 (Mitchell name clash)'])
P = 'data/venues/vec_booth_venue.csv'
if not os.path.exists('data/venues/vec_booth_venue_pre_mitchell_20261219.csv'):
    shutil.copy(P, 'data/venues/vec_booth_venue_pre_mitchell_20261219.csv')
rows = list(csv.DictReader(open(P)))
ov = dict(OV); n = 0
for r in rows:
    if r['booth_id'] in ov:
        r['venue_id'], r['method'], r['score'], r['dist_km'] = ov[r['booth_id']], 'manual', '1.0', ''; n += 1
with open(P, 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
print(f'{n} of {len(OV)} booths overridden')
# build_db: 'manual' counts as located
B = 'src/build_db.py'; s = open(B).read()
old = "WHEN m.method IN ('exact_unique','exact_cluster','exact_nearest') THEN 'aec_name_match'"
if "'manual'" not in s:
    shutil.copy(B, 'src/build_db_pre_mitchell_20261219.py')
    assert s.count(old) == 1
    open(B, 'w').write(s.replace(old, "WHEN m.method IN ('exact_unique','exact_cluster','exact_nearest','manual') THEN 'aec_name_match'", 1))
    print('build_db: manual matches count as located')
# match_venues: apply the overrides whenever it is re-run
M = 'src/match_venues.py'; s = open(M).read()
old = "    m = pd.DataFrame(rows)\n"
if 'vec_venue_overrides' not in s:
    shutil.copy(M, 'src/match_venues_pre_mitchell_20261219.py')
    assert s.count(old) == 1
    open(M, 'w').write(s.replace(old, old + """    ov_path = os.path.join(out, 'vec_venue_overrides.csv')   # hand-checked fixes for name clashes (e.g. Mitchell, 19 Dec 2026)
    if os.path.exists(ov_path):
        ov = pd.read_csv(ov_path).set_index('booth_id').venue_id
        hit = m.booth_id.isin(ov.index)
        m.loc[hit, 'venue_id'] = m.loc[hit, 'booth_id'].map(ov); m.loc[hit, 'method'] = 'manual'; m.loc[hit, 'score'] = 1.0; m.loc[hit, 'dist_km'] = None
        print(f'overrides applied: {int(hit.sum())}')
""", 1))
    print('match_venues: overrides applied on re-run')
