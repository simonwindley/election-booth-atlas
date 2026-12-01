"""Upper-house how-to-vote cards, version 2: read the PDF's laid-out text (pdftotext -layout) instead of word boxes.

A ballot strip on a card prints as a line of group letters with a line of numbers under it; pair each number with the
letter in the same column. A strip belongs to the region named just above it ('Eastern Victoria Region', on statewide
cards), else to the region it fits: every letter on that region's ballot, and the registrant's own group numbered 1.
Cards that number only their own box and say to number the rest 'in the order of your choosing' are recorded as open.
Usage: python3 tools/parse_htv_lc2.py  -> raw/htv/cards_vic2026_lc.json (+ a printed table)
"""
import json, os, re, subprocess
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RNAMES = {'vicr-eastern-victoria': 'eastern victoria', 'vicr-north-eastern-metropolitan': 'north-eastern metropolitan', 'vicr-northern-metropolitan': 'northern metropolitan',
          'vicr-northern-victoria': 'northern victoria', 'vicr-south-eastern-metropolitan': 'south-eastern metropolitan', 'vicr-southern-metropolitan': 'southern metropolitan',
          'vicr-western-metropolitan': 'western metropolitan', 'vicr-western-victoria': 'western victoria'}
norm = lambda s: re.sub(r'[^a-z]', '', (s or '').lower())
OWN = {'Australian Labor Party': 'ALP', 'Liberal': 'LIB', 'The Nationals': 'LIB', 'The Greens': 'GRN', 'One Nation Victoria': 'ONP', 'Victorian Socialists': 'VSP',
       'Legalise Cannabis Victoria': 'LCP', 'Family First': 'FFP', 'Labour DLP': 'DLP', 'Libertarian (formerly Liberal Democrats)': 'LDP', 'Animal Justice Party': 'AJP',
       'Shooters, Fishers and Farmers Party Victoria': 'SFF', 'Australian Democrats': 'DEM', 'Affordable Housing Now – Sustainable Australia Party': 'SAP', 'Citizens Party': 'ACP'}


def regions():
    L = json.load(open(os.path.join(ROOT, 'site/data/live/lc_latest.json')))['regions']
    return {rid: {g['letter']: g['party'] for g in r['groups'] if g['letter']} for rid, r in L.items()}


def toks(line):
    return [(m.group(), (m.start() + m.end()) / 2) for m in re.finditer(r'\S+', line)]


def strips(path):
    txt = subprocess.run(['pdftotext', '-layout', path, '-'], capture_output=True, text=True).stdout
    open_hint = bool(re.search(r'order of your choos|your choices? from|your own choice|in any order', txt, re.I))
    lines = txt.split('\n'); out = []
    for i, line in enumerate(lines):
        T = toks(line)
        L = [(t, c) for t, c in T if re.fullmatch(r'[A-Z]', t)]
        if len(L) < 3 or len(L) < 0.6 * len(T):
            continue
        for j in range(i + 1, min(i + 4, len(lines))):
            N = [(int(t), c) for t, c in toks(lines[j]) if re.fullmatch(r'\d{1,2}', t)]
            if len(N) >= 1:
                break
        else:
            continue
        # split the letter line into strips where ballot order restarts
        segs, cur = [], []
        for t, c in L:
            if cur and t <= cur[-1][0]:
                segs.append(cur); cur = []
            cur.append((t, c))
        segs.append(cur)
        for seg in segs:
            lo, hi = seg[0][1] - 8, seg[-1][1] + 8
            cells = []
            for t, c in seg:
                n = [k for k, x in N if abs(x - c) <= 5 and lo <= x <= hi]
                cells.append((t, n[0] if n else None))
            # the region named just above this strip, in the same columns
            reg = None
            for k in range(i - 1, max(-1, i - 6), -1):
                low = lines[k].lower()
                for rid, nm in RNAMES.items():
                    p = low.find(nm)
                    if p >= 0 and lo - 30 <= p <= hi + 10:
                        if reg is None or len(nm) > len(RNAMES[reg]):
                            reg = rid
                if reg:
                    break
            out.append({'cells': cells, 'region': reg, 'open': open_hint})
    return out


def main():
    R = regions()
    pick = json.load(open(os.path.join(ROOT, 'raw/htv/lc_pick_2026.json')))
    reg_all = {}   # every downloaded LC registration, by region|registrant, so statewide cards fill other regions too
    d = json.load(open(os.path.join(ROOT, 'site/data/live/daily.json')))['htv']['cards']
    for c in d:
        if c.get('house') == 'LC' and c.get('registration'):
            reg_all.setdefault(f"{c['contest_id']}|{(c.get('registrant') or '').strip()}", []).append(str(c['registration']))
    out, unread = {}, []
    cache = {}
    for key in sorted(set(pick) | set(reg_all)):
        rid, registrant = key.split('|', 1)
        own = OWN.get(registrant)
        regs = list(dict.fromkeys(pick.get(key, []) + reg_all.get(key, [])))
        best = None
        for reg in regs:
            path = os.path.join(ROOT, 'raw/htv/2026', f'{reg}.pdf')
            if not os.path.exists(path):
                continue
            if reg not in cache:
                try:
                    cache[reg] = strips(path)
                except Exception as e:
                    cache[reg] = []
            for s in cache[reg]:
                letters = [t for t, n in s['cells']]
                if s['region'] and s['region'] != rid:
                    continue
                if not all(L in R[rid] for L in letters):
                    continue
                nums = sorted(n for t, n in s['cells'] if n)
                order = [t for t, n in sorted([c for c in s['cells'] if c[1]], key=lambda c: c[1])]
                if not order:
                    continue
                if own and R[rid].get(order[0]) != own:
                    continue          # the registrant's own group must be number 1
                ok = nums == list(range(1, len(nums) + 1))
                kind = 'order' if ok and len(order) >= 5 else 'open' if len(order) == 1 and s['open'] else 'partial'
                sc = (kind == 'order', s['region'] == rid, len(order))
                if best is None or sc > best[0]:
                    best = (sc, {'registration': reg, 'kind': kind, 'order': order, 'parties': [R[rid][L] for L in order]})
        if best:
            out[key] = best[1]
        elif key in pick:
            unread.append(key)
    json.dump({'cards': out, 'unread': unread}, open(os.path.join(ROOT, 'raw/htv/cards_vic2026_lc.json'), 'w'), indent=1)
    print('read', len(out), Counter(v['kind'] for v in out.values()), 'unread', len(unread))
    for k in sorted(out):
        if OWN.get(k.split('|', 1)[1]):
            v = out[k]; print(f"  {k:<92} {v['kind']:<7} {v['registration']:>5} {' > '.join(v['parties'])}")
    print('unread (parties):', [k for k in unread if OWN.get(k.split('|', 1)[1])])


if __name__ == '__main__':
    main()
