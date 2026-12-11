"""Replay what the Atlas site showed at time T: site code + data as committed before T, the live feed as published before T.
Usage: python3 replay.py <ISO time> [<ISO time> ...]  -> out/<T>.json via the site's own dashRows (playwright, port 8791)."""
import subprocess, sys, os, json
R = '/tmp/claude-0/sp/eba'; W = '/tmp/claude-0/sp/replay/site_wt'; OUT = '/tmp/claude-0/sp/replay/out'
os.makedirs(OUT, exist_ok=True)
g = lambda *a: subprocess.run(['git', '-C', R] + list(a), capture_output=True, text=True).stdout.strip()
for T in sys.argv[1:]:
    code = g('rev-list', '-1', '--before=' + T, 'origin/main', '--', 'site', ':(exclude)site/data/live')
    if T < '2026-11-28T13:29:41Z':   # the debug hook (window.__atlas) arrived in ddfca520; earlier moments use that version (flagged)
        code = g('rev-parse', 'ddfca520')
    feed = g('rev-list', '-1', '--before=' + T, 'origin/main', '--', 'site/data/live/latest.json')
    subprocess.run(['git', '-C', W, 'checkout', '-q', '-f', '--detach', code], check=True)
    subprocess.run(['git', '-C', W, 'checkout', '-q', feed, '--', 'site/data/live'], check=True)
    if os.path.exists(os.path.join(OUT, T.replace(':', '') + '.json')): print(T, 'done already'); continue
    r = subprocess.run(['node', '/tmp/claude-0/sp/replay/dash_at.mjs', os.path.join(OUT, T.replace(':', '') + '.json'), code, feed],
                       cwd='/tmp/claude-0/sp/replay', capture_output=True, text=True, timeout=240)
    print(T, code[:8], feed[:8], (r.stdout + r.stderr).strip().splitlines()[-1:] if (r.stdout + r.stderr).strip() else '')
