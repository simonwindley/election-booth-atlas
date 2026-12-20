"""Carry the 20 Dec 2026 party-code split (tools/recode_parties_20261220.py) into the site's data files, surgically:
only rows whose party code changed are touched (a full src.export_site would regress hand-patched site files).
  candidates, lc_candidates          by candidate id, from the database
  contest_party, shares              rows for the contests (booths) with a changed candidate, re-aggregated from the database
  lc_groups, lc_result, lc_cbc       by party name, the current rules (src.parties)
  lc_flows                           by candidate name, from the database's upper-house candidates
  sen_booth_party, sen_div_groups    regenerated from the database (they are plain aggregates of sen_groups)
The 2026 live files (site/data/live/) are left as published. Originals: tools/backups/recode_20261220/.
Usage python3 tools/patch_site_party_codes_20261220.py
"""
import os, sys, gzip, json, sqlite3
from collections import Counter, defaultdict
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from src.parties import canon_from_name
AFF = {'FRP', 'RUA', 'SAP', 'SAL', 'CYA', 'REA'}
D = os.path.join(ROOT, 'site/data')
con = sqlite3.connect(os.path.join(ROOT, 'data/elections.sqlite'))
def ld(n): return json.load(gzip.open(os.path.join(D, n + '.json.gz')))
def sv(n, d):
    with gzip.open(os.path.join(D, n + '.json.gz'), 'wt', compresslevel=9) as f: json.dump(d, f, separators=(',', ':'))
def touch(old, new): return new != old and (old in AFF or new in AFF or (old, new) == ('ALP', 'DLP'))
log = Counter()

# lower house: candidates
db = {(e, k): p for e, k, p in con.execute('select election_id, candidate_id, party from candidates')}
t = ld('candidates'); c = t['cols']; ie, ik, ip, ic = c.index('election_id'), c.index('candidate_id'), c.index('party'), c.index('contest_id')
changed = set()
for r in t['rows']:
    new = db.get((r[ie], r[ik]))
    if new and touch(r[ip], new):
        log[('candidates', r[ip], new)] += 1; r[ip] = new; changed.add((r[ie], r[ic]))
sv('candidates', t)
# contest_party: re-aggregate the changed contests
els = sorted({e for e, _ in changed}); agg = defaultdict(float)
bcon = {(e, b): k for e, b, k in con.execute('select election_id, booth_id, contest_id from booths')}
for e, b, k, v in con.execute('select election_id, booth_id, candidate_id, votes from fp_votes'):
    if e not in els: continue
    cid = bcon.get((e, b))
    if (e, cid) in changed: agg[(e, cid, db.get((e, k), 'INFORMAL') if k != 'INFORMAL' else 'INFORMAL')] += v or 0
t = ld('contest_party'); c = t['cols']
keep = [r for r in t['rows'] if (r[0], r[1]) not in changed]
add = [[e, k, p, int(v)] for (e, k, p), v in sorted(agg.items())]
log[('contest_party rows replaced', len(t['rows']) - len(keep), len(add))] += 1
t['rows'] = keep + add; sv('contest_party', t)
# shares: booths of the changed contests
bt = ld('booths'); bc = bt['cols']; booths = {(r[0], r[bc.index('booth_id')]) for r in bt['rows'] if (r[0], r[bc.index('contest_id')]) in changed}
t = ld('shares'); c = t['cols']
keep = [r for r in t['rows'] if (r[0], r[1]) not in booths]
add = []
for e in sorted({e for e, _ in booths}):
    for x in con.execute('SELECT election_id, booth_id, party, votes, ROUND(share, 4) FROM booth_party_share WHERE election_id = ?', (e,)):
        if (x[0], x[1]) in booths: add.append(list(x))
log[('shares rows replaced', len(t['rows']) - len(keep), len(add))] += 1
t['rows'] = keep + add; sv('shares', t)

# upper house
dbl = {(e, k): (p, nm) for e, k, p, nm in con.execute('select election_id, candidate_id, party, name from lc_candidates')}
t = ld('lc_candidates'); c = t['cols']; ie, ik, ip = c.index('election_id'), c.index('candidate_id'), c.index('party')
for r in t['rows']:
    x = dbl.get((r[ie], r[ik]))
    if x and touch(r[ip], x[0]): log[('lc_candidates', r[ip], x[0])] += 1; r[ip] = x[0]
sv('lc_candidates', t)
for n in ('lc_groups', 'lc_result'):
    t = ld(n); c = t['cols']; ip, inm = c.index('party'), c.index('party_name')
    for r in t['rows']:
        new = canon_from_name(r[inm] or '')
        if r[inm] and touch(r[ip], new): log[(n, r[ip], new)] += 1; r[ip] = new
    sv(n, t)
t = ld('lc_cbc')
for e, regs in t.items():
    for reg, v in regs.items():
        for g in (v.get('groups') or {}).values() if isinstance(v.get('groups'), dict) else []:
            new = canon_from_name(g.get('name') or '')
            if g.get('name') and not g['name'].startswith('Group ') and touch(g.get('party'), new): log[('lc_cbc', g.get('party'), new)] += 1; g['party'] = new
sv('lc_cbc', t)
nm_party = defaultdict(dict)
for e, cid, p, nm in con.execute('select election_id, contest_id, party, name from lc_candidates'):
    if nm and nm != 'ATL': nm_party[(e, cid)][nm] = p
t = ld('lc_flows'); c = t['cols']
for r in t['rows']:
    m = nm_party.get((r[0], r[1]), {})
    for ni, pi in ((3, 4), (5, 6)):
        nm = r[ni] or ''
        new = m.get(nm) or next((p for k, p in m.items() if nm.startswith(k + ' ')), None)
        if new and touch(r[pi], new): log[('lc_flows', r[pi], new)] += 1; r[pi] = new
sv('lc_flows', t)

# Senate: plain aggregates of sen_groups
for n, q in (('sen_booth_party', 'SELECT election_id, booth_id, party, SUM(atl) AS atl, SUM(votes) AS votes FROM sen_groups GROUP BY 1, 2, 3'),
             ('sen_div_groups', 'SELECT election_id, contest_id, grp, party_name, party, SUM(atl) AS atl, SUM(votes) AS votes FROM sen_groups GROUP BY 1, 2, 3, 4, 5')):
    t = ld(n); old = {tuple(r) for r in t['rows']}
    rows = [list(x) for x in con.execute(q)]
    same = sum(tuple(r) in old for r in rows)
    log[(n, 'rows', len(t['rows']), '->', len(rows), 'identical', same)] += 1
    t['rows'] = rows; sv(n, t)
for k, v in sorted(log.items(), key=str): print(v, k)
