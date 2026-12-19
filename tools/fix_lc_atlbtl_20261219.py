"""Put back the upper house's above/below-the-line split, lost when regions were declared (17 Dec patch).

1. live/vec_live.py: a declared region keeps each group's ATL/BTL from the previous feed (or the newest snapshot that has
   them) when the group's total is unchanged. Backup: live/vec_live_pre_atlbtl_20261219.py.
2. site/data/live/lc_latest.json: ATL/BTL copied from the last pre-declaration feed (git 97d310a, 17 Dec 04:46 UTC),
   only for groups whose total votes are identical (checked: all 104 groups in 8 regions).
Run from the project root. Re-running is harmless."""
import json, re, shutil, subprocess, sys, os

# 1. the feed
P = 'live/vec_live.py'
s = open(P).read()
if 'def lc_keep_split' not in s:
    shutil.copy(P, 'live/vec_live_pre_atlbtl_20261219.py')
    old = "def lc_groups_from_candidates(rid, cands, template, formal):"
    new = '''def lc_keep_split(rid, groups, template):
    """ATL/BTL for a declared region's groups (the declared page doesn't split them): from the template, else the newest
    snapshot that has them, where the group's total is unchanged"""
    def find(src):
        return {(g.get('letter') or g['name']): g for g in (src or {}).get('groups', []) if g.get('atl') is not None}
    pool = find(template)
    if not pool and LC_OUT_DIR:
        for snap in sorted(glob.glob(os.path.join(LC_OUT_DIR, 'snapshots', 'lc_*.json.gz')), reverse=True):
            try:
                pool = find(json.load(gzip.open(snap, 'rt')).get('regions', {}).get(rid))
            except Exception:
                continue
            if pool:
                break
    for g in groups:
        t = pool.get(g.get('letter') or g['name'])
        if t and t.get('votes') == g.get('votes'):
            g['atl'], g['btl'] = t['atl'], t['btl']
    return groups


def lc_groups_from_candidates(rid, cands, template, formal):'''
    assert s.count(old) == 1
    s = s.replace(old, new, 1)
    old = "            groups = lc_groups_from_candidates(rid, parse_candidate_fp_table(p.tables), template, summary.get('formal'))"
    assert s.count(old) == 1
    s = s.replace(old, old + "\n            groups = lc_keep_split(rid, groups, template)", 1)
    open(P, 'w').write(s)
    print('feed patched')
else:
    print('feed already patched')

# 2. the data
pre = json.loads(subprocess.run(['git', 'show', '97d310a:site/data/live/lc_latest.json'], capture_output=True, text=True, check=True).stdout)['regions']
L = 'site/data/live/lc_latest.json'
d = json.load(open(L))
n = bad = 0
for rid, r in d['regions'].items():
    ga = {(g.get('letter') or g['name']): g for g in pre[rid]['groups']}
    for g in r['groups']:
        t = ga.get(g.get('letter') or g['name'])
        if t and t.get('atl') is not None and t['votes'] == g['votes']:
            g['atl'], g['btl'] = t['atl'], t['btl']; n += 1
        else:
            bad += 1; print('  not restored:', rid, g.get('letter'), g['name'])
json.dump(d, open(L, 'w'), separators=(',', ':'))
print(f'restored ATL/BTL for {n} groups; {bad} not restored')
