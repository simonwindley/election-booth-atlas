"""Put the change log in site/data/live/changes.json from when it began recording vote changes (23:55 UTC 3 Dec; before that the history is
rebuilt from the snapshots, live/history_from_snapshots.py) into live/archive/changes_YYYY-MM-DD.csv, skipping changes the archive already has,
then sort each day's file by time. Safe to run more than once. Run from the repo root: python3 live/archive_backfill.py"""
import csv, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vec_live as V
LIVE = os.path.join('site', 'data', 'live')
log = json.load(open(os.path.join(LIVE, 'changes.json'))); feed = json.load(open(os.path.join(LIVE, 'latest.json')))
os.makedirs(V.ARCHIVE_DIR, exist_ok=True)
have = set()
for f in os.listdir(V.ARCHIVE_DIR):
    if f.startswith('changes_') and f.endswith('.csv'):
        for r in csv.DictReader(open(os.path.join(V.ARCHIVE_DIR, f))): have.add((r['at'], r['contest_id'], r['booth_id'], r['what']))
SINCE = '2026-12-03T23:55'
todo = [ch for ch in reversed(log) if ch['at'] >= SINCE and (ch['at'], ch['contest_id'], ch.get('booth_id') or '', ch.get('what', '')) not in have]
V.archive_changes(todo, feed)
for f in sorted(os.listdir(V.ARCHIVE_DIR)):
    if not (f.startswith('changes_') and f.endswith('.csv')): continue   # the live archive only (from_snapshots/ is its own folder)
    p = os.path.join(V.ARCHIVE_DIR, f); rows = list(csv.reader(open(p))); head, body = rows[0], rows[1:]
    body.sort(key=lambda r: r[0])   # stable: keeps each change's candidate rows together
    with open(p, 'w', newline='') as fh: w = csv.writer(fh); w.writerow(head); w.writerows(body)
    print(f, len(body), 'rows')
print('added', len(todo), 'changes')
