"""Upper-house how-to-vote cards, 2026, as CSV: data/htv/htv_cards_lc.csv, one row per numbered box above the line
(group-level), plus one row per 'open' card (1 in the party's box, the rest the voter's choice).
Source: raw/htv/cards_vic2026_lc.json (tools/htv_lc_consolidate.py). method: read (by eye from the card), text (text-layer
parser), read (below the line) for a card numbering candidates. Cards superseded by the group's own card are left out.
Re-run: python3 tools/htv_lc_consolidate.py && python3 tools/build_htv_lc_csv.py"""
import csv, json, os
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
C = json.load(open(os.path.join(R, 'raw/htv/cards_vic2026_lc.json')))['cards']
L = json.load(open(os.path.join(R, 'site/data/live/lc_latest.json')))['regions']
G = {rid: {g['letter']: g for g in r['groups'] if g['letter']} for rid, r in L.items()}
reg = {}
for c in json.load(open(os.path.join(R, 'site/data/live/daily.json')))['htv']['cards']:
    if c.get('house') == 'LC': reg[(c['contest_id'], str(c['registration']))] = c
rows = []
for k, v in sorted(C.items()):
    rid, registrant = k.split('|', 1)
    if v['kind'] == 'superseded': continue
    rg = reg.get((rid, str(v.get('registration', ''))), {})
    base = dict(election='vic2026', house='LC', contest_id=rid, region=L[rid]['name'] if rid in L else rid, registration=v.get('registration', ''),
                registrant=registrant, card_type=v['kind'], method=v.get('method', ''), registered=rg.get('registered', ''), pdf=rg.get('pdf', ''), note=v.get('note', ''))
    if v['kind'] == 'open':
        rows.append(dict(base, position='', group_letter='', group_name='', group_party='')); continue
    for i, L2 in enumerate(v['order'], 1):
        g = G.get(rid, {}).get(L2, {})
        rows.append(dict(base, position=i, group_letter=L2, group_name=g.get('name', ''), group_party=g.get('party', '')))
cols = ['election', 'house', 'contest_id', 'region', 'registration', 'registrant', 'card_type', 'method', 'position', 'group_letter', 'group_name', 'group_party', 'registered', 'pdf', 'note']
with open(os.path.join(R, 'data/htv/htv_cards_lc.csv'), 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=cols); w.writeheader(); w.writerows(rows)
print(f'htv_cards_lc.csv: {len(rows)} rows, {len({(r["contest_id"], r["registrant"]) for r in rows})} cards')
