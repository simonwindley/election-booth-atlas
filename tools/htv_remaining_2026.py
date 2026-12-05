"""What is still unread: tools/htv_missing_2026.py's list minus everything in cards_vic2026_manual2.json and the vote-1-only list."""
import json, os, collections
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
m = json.load(open(os.path.join(R, 'raw/htv/missing_2026.json')))
M2 = json.load(open(os.path.join(R, 'raw/htv/cards_vic2026_manual2.json')))['cards']
V1 = json.load(open(os.path.join(R, 'raw/htv/manual_reads_20261205/no_order.json')))
cov = {(cid, x['owner']) for e in M2.values() for cid, x in e['contests'].items()} | {(x['cid'], x['owner']) for x in V1}
rem = [x for x in m if (x['cid'], x['owner']) not in cov]
json.dump(rem, open(os.path.join(R, 'raw/htv/remaining_2026.json'), 'w'), indent=0)
g = collections.defaultdict(list)
for x in rem: b = x.get('best'); g[(b[1], b[2]) if b else (None, None)].append(x['cid'][4:] + ':' + x['surname'])
print(len(m) - len(rem), 'of', len(m), 'resolved;', len(rem), 'still to read')
for k, v in sorted(g.items(), key=lambda kv: -len(kv[1])): print(' ', k, v)
