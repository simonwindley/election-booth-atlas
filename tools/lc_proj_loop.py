"""Keep the upper-house projection (site/data/live/lc_proj.json) in step with the count.

The lower-house projection is worked out in the browser from every feed, so it moves on its own. The upper-house one is a full
STV count re-run ~540 times per region (108 scenarios x 5), so it runs here, in a second terminal beside live/vec_live.py:

    python3 tools/lc_proj_loop.py            # check every 10 minutes; re-run when the upper-house count has moved
    python3 tools/lc_proj_loop.py --once     # one check (and re-run if needed), then stop
    python3 tools/lc_proj_loop.py --no-push  # write lc_proj.json but leave git to you

A re-run happens when lc_latest.json (written by vec_live.py) has more formal votes in any region than the count the current
projection was run on. Each region runs in turn (a couple of minutes each), then the parts are merged into lc_proj.json, which is
committed on its own ('lc projection <time>') and pushed, pulling first so it sits on top of the feed commits.
"""
import argparse, json, os, subprocess, sys, time, glob, datetime
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
A = os.path.join(ROOT, 'analysis', 'lc2026'); LIVE = os.path.join(ROOT, 'site', 'data', 'live')
OUT = os.path.join(LIVE, 'lc_proj.json'); PARTS = os.path.join(A, 'parts_loop')

def counted(path):
    try: d = json.load(open(path))
    except Exception: return None, {}
    return d.get('fetched_at'), {k: (r.get('formal') or 0) for k, r in (d.get('regions') or {}).items()}

def proj_basis():
    try: j = json.load(open(OUT))
    except Exception: return None, {}
    return j.get('lc_fetched'), j.get('_formal', {})

def run(push):
    fetched, now = counted(os.path.join(LIVE, 'lc_latest.json'))
    if not now: print('no lc_latest.json yet'); return False
    pf, before = proj_basis()
    moved = [k for k, v in now.items() if v > before.get(k, 0)] if before else list(now)
    if not moved: print(time.strftime('%H:%M'), 'upper-house count unchanged since the last projection; nothing to do'); return False
    print(time.strftime('%H:%M'), f'count moved in {len(moved)} region(s) (feed {fetched}); re-running all eight')
    os.makedirs(PARTS, exist_ok=True)
    for f in glob.glob(os.path.join(PARTS, '*.json')): os.remove(f)
    for rid in sorted(now):
        t0 = time.time(); r = subprocess.run([sys.executable, 'lcproj.py', '../../site/data', os.path.join(PARTS, rid + '.json'), 'cards_vic2026_lc.json', '4', rid], cwd=A, capture_output=True, text=True)
        if r.returncode: print('  failed', rid, r.stderr[-400:]); return False
        print(f'  {rid} {time.time() - t0:.0f}s')
    tmp = OUT + '.new'
    r = subprocess.run([sys.executable, 'lcproj.py', 'merge', tmp] + sorted(glob.glob(os.path.join(PARTS, '*.json'))), cwd=A, capture_output=True, text=True)
    if r.returncode or not os.path.exists(tmp): print('  merge failed', r.stderr[-400:]); return False
    j = json.load(open(tmp)); j['_formal'] = now; json.dump(j, open(tmp, 'w'), separators=(',', ':')); os.replace(tmp, OUT)
    print('  wrote', OUT)
    if push:
        stamp = datetime.datetime.now().strftime('%Y-%m-%d %H:%M')
        cmd = f'git add site/data/live/lc_proj.json && (git diff --cached --quiet || git commit -q -m "lc projection {stamp}") && (git pull -q --rebase --autostash || true) && git push -q'
        for attempt in range(3):
            r = subprocess.run(cmd, shell=True, cwd=ROOT, capture_output=True, text=True)
            if r.returncode == 0: print('  pushed'); break
            print('  push failed, retrying:', r.stderr[-200:]); time.sleep(20)
    return True

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--once', action='store_true'); ap.add_argument('--no-push', action='store_true'); ap.add_argument('--every', type=int, default=10, help='minutes between checks')
    a = ap.parse_args()
    while True:
        try: run(not a.no_push)
        except Exception as e: print('error:', e)
        if a.once: break
        time.sleep(60 * a.every)
