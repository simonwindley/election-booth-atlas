"""Export every 2026 Assembly how-to-vote card the model uses, plus the candidates who registered a card with no order.
    python3 tools/htv_export_2026.py
 -> data/htv/htv_orders_2026.csv : one row per card: seat, whose card, registration, then the full order in one readable column
                                    (and one column per position); candidates with a vote-1 / partial / withdrawn card are rows with the reason
 -> data/htv/htv_cards_2026.csv  : long format, one row per numbered box (same columns as data/htv/htv_cards.csv)"""
import json, os, csv
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
H = json.load(open(os.path.join(R, 'site/data/htv_vic2026.json')))['cards']
L = json.load(open(os.path.join(R, 'site/data/live/latest.json')))['contests']
NO = json.load(open(os.path.join(R, 'raw/htv/manual_reads_20261205/no_order.json')))
reg = {}
for r in json.load(open(os.path.join(R, 'site/data/live/daily.json')))['htv']['cards']: reg.setdefault((r['contest_id'], r['registration']), r)
src = {}
for e in json.load(open(os.path.join(R, 'raw/htv/cards_vic2026_all.json')))['cards'].items():
    for cid, x in e[1]['contests'].items(): src[(e[0], cid)] = x.get('method', '')
seat = lambda cid: cid[4:].replace('-', ' ').title()
C = {cid: {k['candidate_id']: k for k in c['candidates']} for cid, c in L.items()}
nm = lambda cid, i: f"{C[cid][i]['surname']}, {C[cid][i].get('given_name') or ''}".strip(', ')
maxn = max(len(c) for c in C.values())
wide, long = [], []
for cid in sorted(H):
    for cd in sorted(H[cid], key=lambda c: (C[cid][c['owner']]['ballot_position'], int(c['reg']) if str(c['reg']).isdigit() else 0)):
        own = C[cid][cd['owner']]; rg = reg.get((cid, str(cd['reg'])), {})
        order = [f"{i}. {nm(cid, x)} ({C[cid][x]['party']})" for i, x in enumerate(cd['order'], 1)]
        row = {'seat': seat(cid), 'contest_id': cid, 'card_of': nm(cid, cd['owner']), 'card_party': own['party'], 'registration': cd['reg'],
               'registrant': cd.get('registrant', ''), 'registered': cd.get('registered', ''), 'has_order': 'yes', 'read_by': src.get((str(cd['reg']), cid), ''),
               'order': ' | '.join(order), 'note': ''}
        for i in range(maxn): row[f'p{i + 1}'] = order[i][order[i].index(' ') + 1:] if i < len(order) else ''
        row['pdf'] = rg.get('pdf', ''); wide.append(row)
        for i, x in enumerate(cd['order'], 1):
            long.append(dict(election='vic2026', house='LA', contest_id=cid, registration=cd['reg'], registrant=cd.get('registrant', ''), card_party=own['party'],
                             owner_candidate=cd['owner'], position=i, candidate_id=x, candidate_name=nm(cid, x), candidate_party=C[cid][x]['party'],
                             registered=cd.get('registered', ''), pdf=rg.get('pdf', ''), parse_check=src.get((str(cd['reg']), cid), '')))
for x in NO:
    own = C[x['cid']][x['owner']]
    row = {'seat': seat(x['cid']), 'contest_id': x['cid'], 'card_of': nm(x['cid'], x['owner']), 'card_party': own['party'], 'registration': '', 'registrant': '',
           'registered': '', 'has_order': 'no', 'read_by': 'by eye', 'order': '', 'note': x['why'], 'pdf': ''}
    for i in range(maxn): row[f'p{i + 1}'] = ''
    wide.append(row)
wide.sort(key=lambda r: (r['seat'], r['has_order'] == 'no', r['card_of']))
cols = ['seat', 'contest_id', 'card_of', 'card_party', 'has_order', 'order', 'note', 'registration', 'registrant', 'registered', 'read_by'] + [f'p{i + 1}' for i in range(maxn)] + ['pdf']
os.makedirs(os.path.join(R, 'data/htv'), exist_ok=True)
with open(os.path.join(R, 'data/htv/htv_orders_2026.csv'), 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=cols); w.writeheader(); w.writerows(wide)
lc = list(long[0].keys())
with open(os.path.join(R, 'data/htv/htv_cards_2026.csv'), 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=lc); w.writeheader(); w.writerows(long)
print(f"htv_orders_2026.csv: {len(wide)} rows ({sum(r['has_order'] == 'yes' for r in wide)} cards with an order, {sum(r['has_order'] == 'no' for r in wide)} without) across {len({r['seat'] for r in wide})} seats; htv_cards_2026.csv: {len(long):,} rows")
