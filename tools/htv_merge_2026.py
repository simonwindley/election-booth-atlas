"""Merge every 2026 card source into raw/htv/cards_vic2026_all.json for src/build_htv.py (HTV_CARDS=...).
Precedence, highest first: _manual2 (5 Dec re-reads: template text layer + by eye), _manual (29 Nov by eye), _openseats, _cloud, cards_vic2026 (parse_htv).
A complete read is used only if it is a full 1..N ordering whose number 1 is the card's registrant (party, or the independent by name);
reads that fail that are dropped and listed. Third-party cards (non-candidates) are kept only when the registrant is a candidate in the seat."""
import json, os, re
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
L = json.load(open(os.path.join(R, 'site/data/live/latest.json')))['contests']
REG = {r['registration']: r for r in json.load(open(os.path.join(R, 'site/data/live/daily.json')))['htv']['cards']}
PARTY = {'Australian Labor Party': 'ALP', 'Liberal': 'LIB', 'The Greens': 'GRN', 'One Nation Victoria': 'ONP', 'Victorian Socialists': 'VSP', 'Family First': 'FFP',
         'Animal Justice Party': 'AJP', 'The Nationals': 'NAT', 'Legalise Cannabis Victoria': 'LCP', 'Shooters, Fishers and Farmers Party Victoria': 'SFF',
         'Australian Democrats': 'DEM', 'Libertarian (formerly Liberal Democrats)': 'LDP', 'Labour DLP': 'DLP', 'Australian Christians': 'ACP'}
up = lambda s: re.sub(r'[^A-Z]', '', s.upper())
def owner_ok(r, cid, first):
    g = REG.get(r); k = next((c for c in L[cid]['candidates'] if c['candidate_id'] == first), None)
    if not g or not k: return False, 'no register entry'
    if g['kind'] == 'party': return (PARTY.get(g['registrant']) in (None, k['party'])), f"registrant {g['registrant']}, card 1 is {k['surname']} ({k['party']})"
    return (up(k['surname'].split('-')[0].split(' ')[0]) in up(g['registrant'])), f"registrant {g['registrant']}, card 1 is {k['surname']} ({k['party']})"
SRC = ['cards_vic2026_manual2.json', 'cards_vic2026_manual.json', 'cards_vic2026_openseats.json', 'cards_vic2026_cloud.json', 'cards_vic2026.json']
out, dropped = {}, []
for f in SRC:
    for r, e in json.load(open(os.path.join(R, 'raw/htv', f)))['cards'].items():
        o = out.setdefault(r, {k: v for k, v in e.items() if k != 'contests'} | {'contests': {}})
        for cid, x in (e.get('contests') or {}).items():
            if cid not in L: continue
            if x.get('status') == 'complete':
                order = x.get('order') or [k for k, _ in sorted(x.get('numbers', {}).items(), key=lambda z: z[1])]
                n = len(L[cid]['candidates'])
                nums = sorted(x['numbers'].values()) if x.get('numbers') else list(range(1, len(order) + 1))
                ok, why = owner_ok(r, cid, order[0]) if order else (False, 'empty')
                if len(order) != n or nums != list(range(1, n + 1)) or not ok:
                    dropped.append((f, r, cid, x.get('method'), why if not ok else f'{len(order)} of {n} numbered')); continue
                x = dict(x, order=order, owner=order[0], src=f)
            cur = o['contests'].get(cid)
            if cur is None or (cur.get('status') != 'complete' and x.get('status') == 'complete'): o['contests'][cid] = x
json.dump({'election': 'vic2026', 'cards': out}, open(os.path.join(R, 'raw/htv/cards_vic2026_all.json'), 'w'))
json.dump(dropped, open(os.path.join(R, 'raw/htv/cards_vic2026_dropped.json'), 'w'), indent=0)
print(len(out), 'registrations;', sum(1 for e in out.values() for x in e['contests'].values() if x.get('status') == 'complete'), 'complete card-seats; dropped', len(dropped), 'reads that fail the checks:')
for d in dropped: print('  ', d)
