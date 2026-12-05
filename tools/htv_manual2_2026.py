"""Collect the 5 Dec 2026 re-reads into raw/htv/cards_vic2026_manual2.json (same shape as parse_htv output):
  - template sheets read from the PDF text layer (tools/htv_template_extract_2026.py; checked against 129 existing cards: all agree)
  - cards read by eye (EYE below: seat -> registration, method, and the numbers by surname as printed)
    python3 tools/htv_manual2_2026.py"""
import json, os, glob, re
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
L = json.load(open(os.path.join(R, 'site/data/live/latest.json')))['contests']
reg = {r['registration']: r for r in json.load(open(os.path.join(R, 'site/data/live/daily.json')))['htv']['cards']}
norm = lambda s: re.sub(r'[^A-Z]', '', s.upper())
EYE = json.load(open(os.path.join(R, 'raw/htv/manual_reads_20261205/eye_reads.json')))
out = {}
def add(r, cid, order, method):
    cands = {c['candidate_id']: c for c in L[cid]['candidates']}
    e = out.setdefault(r, {'registrant': reg.get(r, {}).get('registrant', ''), 'kind': reg.get(r, {}).get('kind', ''), 'registered': reg.get(r, {}).get('registered', ''), 'contests': {}})
    e['contests'][cid] = {'order': order, 'status': 'complete', 'owner': order[0], 'party': cands[order[0]]['party'], 'method': method}
for f in sorted(glob.glob(os.path.join(R, 'raw/htv/manual_reads_20261205/tpl_*.json'))):
    r = re.search(r'tpl_(\d+)_p', f).group(1)
    for cid, v in json.load(open(f)).items():
        if v['full']: add(r, cid, [k for k, _ in sorted(v['numbers'].items(), key=lambda z: z[1])], 'template-text')
        elif v.get('one_missing'):   # the 1 printed in a highlighted box the text layer misses; 2..N all read (1562: checked against 52 existing Coalition cards, all agree)
            add(r, cid, [v['one_missing']] + [k for k, _ in sorted(v['numbers'].items(), key=lambda z: z[1])], 'template-text+1')
bad = []
for x in EYE:
    cid = x['cid']; cands = L[cid]['candidates']
    ids = {}
    for sur, n in x['numbers'].items():
        k = [c for c in cands if c['candidate_id'] == sur] if sur.startswith('vic-') else [c for c in cands if norm(c['surname']) == norm(sur)]
        if len(k) != 1: bad.append((cid, sur)); continue
        ids[k[0]['candidate_id']] = n
    if sorted(ids.values()) != list(range(1, len(cands) + 1)): bad.append((cid, 'not a full 1..N ordering', x['reg'])); continue
    add(x['reg'], cid, [k for k, _ in sorted(ids.items(), key=lambda z: z[1])], 'manual-eye')
json.dump({'note': 'Re-reads of 5 Dec 2026: template sheets from the text layer, other cards by eye. See tools/htv_manual2_2026.py.', 'cards': out},
          open(os.path.join(R, 'raw/htv/cards_vic2026_manual2.json'), 'w'), indent=0)
print(sum(len(e['contests']) for e in out.values()), 'card-seats written;', 'problems:', bad)
