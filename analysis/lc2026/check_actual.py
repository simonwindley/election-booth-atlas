import json, gzip, csv, collections
from stv import count, toks
for y in ('2022', '2025'):
    d = json.load(gzip.open(f'sen{y}.json.gz')); G = d['groups']
    src = f'aec-senate-formalpreferences-{"27966" if y=="2022" else "31496"}-VIC.csv'
    hdr = next(csv.reader(open(src)))[6:]; cands = collections.Counter(c.split(':', 1)[0] for c in hdr); cands = {k: v - 1 for k, v in cands.items()}
    agg = collections.Counter()
    for div, v, k, s, n in d['rows']: agg[s] += n
    ballots = [(toks(s), n) for s, n in agg.items()]
    el, info = count(ballots, 6, cands=cands)
    print(y, 'elected:', [G[g][1] for g in el], 'quota', info['quota'], 'exhausted %.1f%%' % (100 * info['exhausted'] / info['formal']))
    print('   last steps:', [(a, G[g][1], round(q, 2)) for a, g, q in info['steps'][-6:]])
