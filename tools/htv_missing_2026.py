"""Which 2026 Assembly candidates registered a how-to-vote card with the VEC but have no complete card in site/data/htv_vic2026.json.
    python3 tools/htv_missing_2026.py [--json out.json]
For each: the seat, candidate, party, first-preference share, the registrations that cover the seat, which are downloaded, and how any parse went."""
import json, os, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
reg = json.load(open(os.path.join(R, 'site/data/live/daily.json')))['htv']['cards']
H = json.load(open(os.path.join(R, 'site/data/htv_vic2026.json')))['cards']
L = json.load(open(os.path.join(R, 'site/data/live/latest.json')))['contests']
have = {(cid, c['owner']) for cid, cs in H.items() for c in cs}
dl = {f[:-4] for f in os.listdir(os.path.join(R, 'raw/htv/2026')) if f.endswith('.pdf')}
P = {}
for f in ['cards_vic2026.json', 'cards_vic2026_cloud.json', 'cards_vic2026_openseats.json', 'cards_vic2026_manual.json', 'cards_vic2026_manual2.json']:
    p = os.path.join(R, 'raw/htv', f)
    if not os.path.exists(p): continue
    for r, v in json.load(open(p))['cards'].items():
        for cid, x in (v.get('contests') or {}).items(): P.setdefault((r, cid), []).append((f, x.get('status')))
PARTY = {'Australian Labor Party': 'ALP', 'Liberal': 'LIB', 'The Greens': 'GRN', 'One Nation Victoria': 'ONP', 'Victorian Socialists': 'VSP', 'Family First': 'FFP',
         'Animal Justice Party': 'AJP', 'The Nationals': 'NAT', 'Legalise Cannabis Victoria': 'LCP', 'Shooters, Fishers and Farmers Party Victoria': 'SFF',
         'Australian Democrats': 'DEM', 'Libertarian (formerly Liberal Democrats)': 'LDP', 'Labour DLP': 'DLP', 'Australian Christians': 'ACP'}
out = []
for cid, c in L.items():
    T = sum((k.get('fp_votes') or 0) for k in c['candidates']) or 1
    for k in c['candidates']:
        if (cid, k['candidate_id']) in have: continue
        rs = [r for r in reg if r['contest_id'] == cid and r['house'] == 'LA']
        if k['party'] in ('IND', '', None): rs = [r for r in rs if r['kind'] == 'independent' and k['surname'].upper().split('-')[0].split(' ')[0] in r['registrant'].upper()]
        else: rs = [r for r in rs if r['kind'] == 'party' and (PARTY.get(r['registrant']) == k['party'] or (k.get('party_name') or '#').lower() in r['registrant'].lower())]
        if not rs: continue
        out.append({'cid': cid, 'owner': k['candidate_id'], 'surname': k['surname'], 'party': k['party'], 'fp': round(100 * (k.get('fp_votes') or 0) / T, 1),
                    'regs': [{'reg': r['registration'], 'type': r['type'], 'dl': r['registration'] in dl, 'parse': P.get((r['registration'], cid), []), 'pdf': r['pdf']} for r in rs]})
print(f'{len(out)} candidates with a registered card but no complete card in the model')
if '--json' in sys.argv: json.dump(out, open(sys.argv[sys.argv.index('--json') + 1], 'w'), indent=0)
