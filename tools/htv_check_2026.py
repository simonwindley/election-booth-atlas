"""Check the how-to-vote cards the model uses against the VEC's register. Exit code 1 (and a list) if anything is unaccounted for.
    python3 tools/htv_check_2026.py [site/data/htv_vic2026.json]
Every Assembly candidate who registered a card must have either a complete card in the file, or an entry in
raw/htv/manual_reads_20261205/no_order.json saying why there is no order (a vote-1 card, a partial card, a card taken down).
Every card in the file must be a full 1..N ordering whose number 1 is a candidate in that seat."""
import json, os, sys, re
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F = sys.argv[1] if len(sys.argv) > 1 else os.path.join(R, 'site/data/htv_vic2026.json')
H = json.load(open(F))['cards']
L = json.load(open(os.path.join(R, 'site/data/live/latest.json')))['contests']
reg = json.load(open(os.path.join(R, 'site/data/live/daily.json')))['htv']['cards']
V = {(x['cid'], x['owner']) for x in json.load(open(os.path.join(R, 'raw/htv/manual_reads_20261205/no_order.json')))}
PARTY = {'Australian Labor Party': 'ALP', 'Liberal': 'LIB', 'The Greens': 'GRN', 'One Nation Victoria': 'ONP', 'Victorian Socialists': 'VSP', 'Family First': 'FFP',
         'Animal Justice Party': 'AJP', 'The Nationals': 'NAT', 'Legalise Cannabis Victoria': 'LCP', 'Shooters, Fishers and Farmers Party Victoria': 'SFF',
         'Australian Democrats': 'DEM', 'Libertarian (formerly Liberal Democrats)': 'LDP', 'Labour DLP': 'DLP', 'Australian Christians': 'ACP'}
have = {(cid, c['owner']) for cid, cs in H.items() for c in cs}
bad = []
for cid, cs in H.items():
    ids = {c['candidate_id'] for c in L[cid]['candidates']}
    for c in cs:
        if sorted(c['order']) != sorted(ids) or c['order'][0] != c['owner']: bad.append(('card not a full ordering of the seat', cid, c.get('reg')))
for cid, c in L.items():
    for k in c['candidates']:
        if (cid, k['candidate_id']) in have or (cid, k['candidate_id']) in V: continue
        rs = [r for r in reg if r['contest_id'] == cid and r['house'] == 'LA']
        if k['party'] in ('IND', '', None): rs = [r for r in rs if r['kind'] == 'independent' and k['surname'].upper().split('-')[0].split(' ')[0] in r['registrant'].upper()]
        else: rs = [r for r in rs if r['kind'] == 'party' and (PARTY.get(r['registrant']) == k['party'] or (k.get('party_name') or '#').lower() in r['registrant'].lower())]
        if rs: bad.append(('registered a card, none in the model and no reason recorded', cid, k['surname'], k['party'], [r['registration'] for r in rs][:4]))
print(f'{F}: {sum(len(v) for v in H.values())} cards, {len(have)} candidates with a card, {len(V)} with a recorded reason for none; problems: {len(bad)}')
for b in bad: print('  ', b)
sys.exit(1 if bad else 0)
