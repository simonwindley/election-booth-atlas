import csv, collections
from model import load, ballots_for
from stv import count
P22, G22 = load('2022', regional=False); P25, G25 = load('2025', regional=False)
fp25 = collections.Counter()
for (k, seq), n in P25['VIC'].items():
    if seq: fp25[seq[0]] += n
standing = set(fp25)
hdr = next(csv.reader(open('aec-senate-formalpreferences-31496-VIC.csv')))[6:]
cc = collections.Counter(c.split(':', 1)[0] for c in hdr); cands = collections.Counter()
for L, k in cc.items(): cands[G25[L][1]] += k - 1
proxy = {'FFP': 'ONP', 'TOP': 'UAP'}
real = ['ALP', 'LIB', 'ALP', 'LIB', 'GRN', 'ALP']
for name, pool, mn in [('2025 ballots, min 6 (self-check)', P25['VIC'], 6), ('2022 ballots -> 2025 count, min 6', P22['VIC'], 6), ('2022 ballots -> 2025, voters stop at 5', P22['VIC'], 5)]:
    b = ballots_for(pool, dict(fp25), standing, minimum=mn, src_min=6, proxy=proxy)
    el, info = count(b, 6, cands=dict(cands))
    print(f'{name}: {el}  {"MATCH" if sorted(el) == sorted(real) else "differs"}  exhausted {100*info["exhausted"]/info["formal"]:.1f}%')
    print('    last:', [(a, g, round(q, 2)) for a, g, q in info['steps'][-5:]])
print('real 2025:', real)
