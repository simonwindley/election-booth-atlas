"""Upper-house how-to-vote cards, 2026: one group order per region and party.
Sources, in order of trust: cards read by eye from the rendered card (method 'read'), the first text parser's full
orders that passed its checks (method 'text', raw/htv/cards_v1_textparse.json), and 'open' cards (1 in the party's box,
2-5 the voter's choice). Labor Western Victoria: card not downloaded; order inferred from Labor's Eastern and Northern
Victoria cards (method 'inferred').  -> raw/htv/cards_vic2026_lc.json"""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
L = json.load(open(os.path.join(ROOT, 'site/data/live/lc_latest.json')))['regions']
R = {rid: {g['letter']: g['party'] for g in r['groups'] if g['letter']} for rid, r in L.items()}
RID = list(R)
READ = json.loads(open(os.path.join(ROOT, 'raw/htv/lc_manual_reads.json')).read())
ONP = {'vicr-eastern-victoria': ('921', 'B I H C E'), 'vicr-north-eastern-metropolitan': ('921', 'G F I E H'), 'vicr-northern-metropolitan': ('921', 'E M F C I'),
       'vicr-northern-victoria': ('921', 'H E D A G'), 'vicr-south-eastern-metropolitan': ('921', 'A I C G K'), 'vicr-southern-metropolitan': ('921', 'D E H F B'),
       'vicr-western-metropolitan': ('921', 'K H G C L'), 'vicr-western-victoria': ('921', 'K M N I F')}
for rid, v in ONP.items():
    READ[f'{rid}|One Nation Victoria'] = list(v)
EXTRA = {'vicr-eastern-victoria|Labour DLP': ['1425', 'E C B I H'], 'vicr-north-eastern-metropolitan|Labour DLP': ['1429', 'E I G H F'],
         'vicr-western-metropolitan|Labour DLP': ['1422', 'A L C K H'], 'vicr-western-victoria|Labour DLP': ['1424', 'L F I K N'],
         'vicr-western-victoria|Family First': ['1212', 'N F M I K C', 'btl'],
         'vicr-northern-metropolitan|HAWLI, Bassima': ['1467', 'J G D L A'],
         'vicr-western-victoria|Australian Labor Party': ['115', 'C D A M E F'],   # Geelong combined card; South Barwon (127) identical   # Group J's own card (registered under its lead candidate)
         }
READ.update(EXTRA)
# the Liberal/Nationals joint ticket in the three country regions
for rid in ('vicr-eastern-victoria', 'vicr-northern-victoria', 'vicr-western-victoria'):
    READ[f'{rid}|The Nationals'] = READ[f'{rid}|Liberal']
OPEN = {'Affordable Housing Now – Sustainable Australia Party': '384', 'Australian Democrats': 'cards say "choose your own preferences"',
        'Shooters, Fishers and Farmers Party Victoria': 'cards: 1 in our box, then at least 4 more', 'Legalise Cannabis Victoria': 'cards: 1 in our box, 2-5 your choice',
        'Citizens Party': '1 then your choices 2-5'}
out = {}
for k, v in READ.items():
    rid = k.split('|')[0]; order = v[1].split()
    assert all(x in R[rid] for x in order), (k, order, R[rid])
    out[k] = {'registration': v[0], 'kind': 'order', 'method': 'read' + (' (below the line)' if len(v) > 2 else ''), 'order': order, 'parties': [R[rid][x] for x in order]}
v1 = json.load(open(os.path.join(ROOT, 'raw/htv/cards_v1_textparse.json')))['cards']
for k, v in v1.items():
    if k not in out and v.get('kind') == 'order' and len(v.get('order', [])) >= 5:
        out[k] = dict(v, method='text')
# a group's own card, read by eye, beats a third party's card that also puts that group first (e.g. Muslim Votes Matter for Group J)
own_first = {(k.split('|')[0], v['order'][0]) for k, v in out.items() if v.get('method', '').startswith('read') and v['kind'] == 'order'}
for k in [k for k, v in out.items() if v.get('method') == 'text' and (k.split('|')[0], v['order'][0]) in own_first]:
    out[k]['kind'] = 'superseded'
for rid in RID:
    for party, note in OPEN.items():
        k = f'{rid}|{party}'
        if any(p == {'Affordable Housing Now – Sustainable Australia Party': 'SAP', 'Australian Democrats': 'DEM', 'Shooters, Fishers and Farmers Party Victoria': 'SFF',
                     'Legalise Cannabis Victoria': 'LCP', 'Citizens Party': 'ACP'}[party] for p in R[rid].values()) and k not in out:
            out[k] = {'kind': 'open', 'method': 'read', 'note': note}
    if rid == 'vicr-northern-victoria':
        out.setdefault(f'{rid}|Animal Justice Party', {'kind': 'open', 'registration': '1011', 'method': 'read', 'note': '1 in our box, 2-5 your choice'})
# Labor WV: read from card 115 (was inferred from Labor's EV/NV order until 1 Dec)
json.dump({'cards': out}, open(os.path.join(ROOT, 'raw/htv/cards_vic2026_lc.json'), 'w'), indent=1)
from collections import Counter
print(len(out), Counter((v['kind'], v['method']) for v in out.values()))
for rid in RID:
    print(rid[5:], '|', '; '.join(f"{(v['parties'][0] if v['kind']=='order' else k.split('|')[1][:12])}:{'>'.join(v.get('parties', ['open'])[1:]) or 'open'}" for k, v in sorted(out.items()) if k.startswith(rid)))
