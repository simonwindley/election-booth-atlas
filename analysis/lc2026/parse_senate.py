"""Parse an AEC Senate formal-preferences file (Victoria) into group-level ballot orders.

For each formal ballot: division, vote collection point, above or below the line, and the order of groups it ranks
(above the line: boxes numbered 1, 2, 3... until the first gap or repeat; below the line: each group in the order
its first candidate is numbered). Output: gzip JSON {groups: {letter: [name, code]}, rows: [[div, vcp, kind, seq, n], ...]}
aggregated over identical rows.
Usage: python3 parse_senate.py <csv> <out.json.gz>
"""
import csv, sys, gzip, json, re
from collections import Counter

CODE = [
    (r'liberal/the nationals|^liberal$', 'LIB'), (r'labor', 'ALP'), (r'greens', 'GRN'), (r'one nation', 'ONP'),
    (r'legalise cannabis', 'LCP'), (r'animal justice', 'AJP'), (r'family first', 'FFP'), (r'victorian socialists', 'VSP'),
    (r'socialist alliance', 'SAL'), (r'sustainable australia', 'SAP'), (r'liberal democrats|libertarian', 'LDP'),
    (r'shooters', 'SFF'), (r'australian democrats', 'DEM'), (r'united australia|trumpet of patriots', 'UAP'),
    (r'hinch', 'DHJ'), (r'citizens party', 'ACP'), (r'fusion', 'FUS'), (r'reason', 'RSN'), (r'federation party', 'AFP'),
    (r'informed medical|people first|australian values|great australian|australia.s voice|progressives|indigenous', 'OTH'),
]


def code(name):
    n = name.lower().strip()
    if not n:
        return 'IND'
    for pat, c in CODE:
        if re.search(pat, n):
            return c
    return 'OTH'


def num(v):
    v = v.strip()
    if v in ('*', '/'):
        return 1
    return int(v) if v.isdigit() else None


def run(src, out):
    f = open(src, newline='', encoding='utf-8-sig')
    rd = csv.reader(f)
    hdr = next(rd)
    cols = hdr[6:]
    letters, groups, atl_idx, btl_idx = [], {}, [], []
    for i, c in enumerate(cols):
        L, nm = c.split(':', 1)
        if L not in groups:          # first column of each letter is the above-the-line box
            groups[L] = [nm, code(nm) if L != 'UG' else 'IND']
            atl_idx.append((i, L))
        else:
            btl_idx.append((i, L))
    agg = Counter()
    n = 0
    for row in rd:
        n += 1
        vals = row[6:]
        btl = {}
        for i, L in btl_idx:
            if i < len(vals) and vals[i]:
                k = num(vals[i])
                if k is not None and k not in btl:
                    btl[k] = L
        kind, seq = None, []
        if 1 in btl and all(k in btl for k in range(1, 7)):
            kind = 'B'
            k = 1
            while k in btl:
                if btl[k] not in seq:
                    seq.append(btl[k])
                k += 1
        else:
            atl = {}
            dup = set()
            for i, L in atl_idx:
                if i < len(vals) and vals[i]:
                    k = num(vals[i])
                    if k is None:
                        continue
                    if k in atl:
                        dup.add(k)
                    atl[k] = L
            kind = 'A'
            k = 1
            while k in atl and k not in dup:
                seq.append(atl[k])
                k += 1
        if not seq:
            continue
        agg[(row[1], row[2], kind, ''.join(x if len(x) == 1 else f'[{x}]' for x in seq))] += 1
    rows = [[d, v, kd, s, c] for (d, v, kd, s), c in agg.items()]
    json.dump({'source': src, 'ballots': n, 'groups': groups, 'rows': rows}, gzip.open(out, 'wt'))
    print(src, 'ballots', n, 'distinct rows', len(rows))


if __name__ == '__main__':
    run(sys.argv[1], sys.argv[2])
