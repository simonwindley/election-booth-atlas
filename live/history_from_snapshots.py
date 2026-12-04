"""Rebuild the count's history from the feed snapshots (site/data/live/snapshots/*.json.gz, lower house): each snapshot against the one before,
booth by booth, in the same CSV layout as the live archive (one row per candidate whose votes moved). Written to live/archive/from_snapshots/.
Two changes to one booth between snapshots show as one. Stops at the snapshot before the live log began recording vote changes (--until).
Run from the repo root in chunks: python3 live/history_from_snapshots.py --start 0 --stop 100   (each chunk appends; --fresh clears first)"""
import argparse, csv, glob, gzip, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vec_live as V
ap = argparse.ArgumentParser(); ap.add_argument('--start', type=int, default=0); ap.add_argument('--stop', type=int, default=10**9)
ap.add_argument('--until', default='2026-12-03T23:55'); ap.add_argument('--fresh', action='store_true'); a = ap.parse_args()
OUT = os.path.join(V.ARCHIVE_DIR, 'from_snapshots')
snaps = [p for p in sorted(glob.glob(os.path.join('site', 'data', 'live', 'snapshots', '2*.json.gz')))]
load = lambda p: json.load(gzip.open(p))
if a.fresh and os.path.isdir(OUT):
    for f in glob.glob(os.path.join(OUT, '*.csv')):
        with open(f, 'w', newline='') as fh: csv.writer(fh).writerow(V.ARCHIVE_COLS)   # emptied back to its header

def diff(prev, new):
    at = new['fetched_at']; out = []; pc = (prev or {}).get('contests', {})
    for cid, c in new['contests'].items():
        o = pc.get(cid) or {}
        np_, op_ = set(c.get('tcp_pair') or []), set(o.get('tcp_pair') or [])
        if np_ != op_ or c.get('tcp_total') != o.get('tcp_total') or c.get('final_pair') != o.get('final_pair'):
            nm = {k['candidate_id']: k.get('surname', '') for k in c.get('candidates', [])}
            what = ('two-candidate pair ' + (' v '.join(nm.get(i, i) for i in c.get('tcp_pair')) if np_ else 'withdrawn')) if np_ != op_ else 'district totals'
            out.append({'at': at, 'contest_id': cid, 'booth_id': None, 'what': what + (' + final count' if c.get('final_pair') and not o.get('final_pair') else '')})
        ob, nb = o.get('booths', {}), c.get('booths', {})
        eff = lambda b, key: (b.get(key) or {}) if b and b.get('reported') else {}
        for bid in list(nb) + [k for k in ob if k not in nb]:
            b, ob_ = nb.get(bid), ob.get(bid)
            if eff(b, 'fp') == eff(ob_, 'fp') and eff(b, 'tcp') == eff(ob_, 'tcp'): continue
            was, now = bool(ob_ and ob_.get('reported')), bool(b and b.get('reported'))
            ch = {'at': at, 'contest_id': cid, 'booth_id': bid, 'what': 'first figures' if now and not was else 'revised' if now else 'withdrawn'}
            for key in ('fp', 'tcp'):
                nv, ov = eff(b, key), eff(ob_, key)
                d = {k: (nv.get(k) or 0) - (ov.get(k) or 0) for k in set(nv) | set(ov)}; d = {k: v for k, v in d.items() if v}
                if d: ch[key] = d
            out.append(ch)
    return out

todo = [i for i in range(len(snaps)) if a.start <= i < a.stop and os.path.basename(snaps[i])[:16].replace('T', 'T') < a.until.replace(':', '')]
prev = load(snaps[todo[0] - 1]) if todo and todo[0] > 0 else None
n = 0
for i in todo:
    new = load(snaps[i]); ch = diff(prev, new); n += len(ch)
    V.archive_changes(ch, new, OUT); prev = new
print(len(snaps), 'snapshots; did', todo[0] if todo else None, '-', todo[-1] if todo else None, ';', n, 'changes')
