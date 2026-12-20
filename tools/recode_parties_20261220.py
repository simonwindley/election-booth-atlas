"""Recode the party codes that src/parties.py used to share between unrelated parties (20 Dec 2026):
RUA was Rise Up Australia and Reason; FRP was the Freedom Party and the Sex Party; SAP was Sustainable Australia and,
for AEC rows, Socialist Alliance; CYA was Country Alliance, the Australian Federation Party and Trumpet of Patriots. Also the 2010 Senate's
Democratic Labor Party group, coded ALP.
Re-runs the current rules (src.parties) on every candidate row's own source name and abbreviation, and changes only rows
whose old or new code is one of those (so hand-coded rows elsewhere are untouched).
Inputs/outputs data/*/candidates.csv, data/*/lc_candidates.csv, data/*/sen_groups.csv (rewritten in place; originals in tools/backups/recode_20261220/)
Usage python3 tools/recode_parties_20261220.py [--apply]
"""
import os, sys, csv, glob, shutil, json
from collections import Counter
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from src.parties import canon_from_aec, canon_from_name
AFF = {'FRP', 'RUA', 'SAP', 'SAL', 'CYA', 'REA'}
apply = '--apply' in sys.argv
changes = Counter(); log = []
for f in sorted(glob.glob(os.path.join(ROOT, 'data/*/candidates.csv')) + glob.glob(os.path.join(ROOT, 'data/*/lc_candidates.csv')) + glob.glob(os.path.join(ROOT, 'data/*/sen_groups.csv'))):
    rows = list(csv.DictReader(open(f, newline='', encoding='utf-8')))
    if not rows or 'party' not in rows[0] or 'party_name' not in rows[0]:
        continue
    fields = list(rows[0].keys()); n = 0
    for r in rows:
        old, nm, ab = r['party'], (r.get('party_name') or '').strip(), (r.get('party_ab_src') or '').strip()
        if not nm and not ab:
            continue
        new = canon_from_aec(ab, nm) if ab else canon_from_name(nm)
        if new == old or not ((old in AFF) or (old == 'OTH' and new in AFF) or (old, new) == ('ALP', 'DLP')):   # ALP->DLP: the 2010 Senate DLP group
            continue
        if old in AFF and new not in AFF | {'OTH', 'UAP'}:
            continue
        changes[(old, new, nm[:45], r['election_id'], os.path.basename(f))] += 1
        r['party'] = new; n += 1
    if n and apply:
        bk = os.path.join(ROOT, 'tools/backups/recode_20261220', os.path.relpath(f, ROOT)); os.makedirs(os.path.dirname(bk), exist_ok=True)
        if not os.path.exists(bk): shutil.copy2(f, bk)
        with open(f, 'w', newline='', encoding='utf-8') as fh:
            w = csv.DictWriter(fh, fieldnames=fields, lineterminator='\n'); w.writeheader(); w.writerows(rows)
agg = Counter()
for (o, n_, nm, e, fn), k in sorted(changes.items()):
    print(f'{o:4} -> {n_:4}  {nm:45} {e:22} {fn:18} {k}'); agg[(o, n_)] += k
print('\ntotal', sum(changes.values()), dict(agg), '(applied)' if apply else '(dry run)')
