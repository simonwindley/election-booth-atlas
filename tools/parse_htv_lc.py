"""Read the upper-house (Legislative Council) part of registered how-to-vote cards: the order of groups above the line.

    python3 tools/parse_htv_lc.py            # raw/htv/2026/*.pdf listed in raw/htv/lc_pick_2026.json -> raw/htv/cards_vic2026_lc.json

A card shows the region's ballot strip: group letters (A, B, C...) with a number under some of them. Every number is paired
with the letter just above it; a strip is a left-to-right run of letters in ballot order (a combined card can carry two
strips, one per district). Each strip is matched to a region by its letters, the names printed under them and the
registrant's own letter (numbered 1). A card that numbers only 1 and says to number 2 to 5 'in the order of your choosing'
is recorded as open. Text layer only (no OCR): cards whose ballot is a picture are listed as unread.
"""
import json, os, re, sys
from collections import defaultdict
import pdfplumber

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
norm = lambda s: re.sub(r'[^a-z]', '', (s or '').lower())


def regions():
    L = json.load(open(os.path.join(ROOT, 'site/data/live/lc_latest.json')))['regions']
    out = {}
    for rid, r in L.items():
        out[rid] = {g['letter']: {'name': g['name'], 'party': g['party']} for g in r['groups'] if g['letter']}
    return out


def strips(pdf_path):
    out = []
    with pdfplumber.open(pdf_path) as pdf:
        for pi, page in enumerate(pdf.pages[:2]):
            words = page.extract_words(keep_blank_chars=False, use_text_flow=False, extra_attrs=['size'])
            text = page.extract_text() or ''
            letters = [w for w in words if re.fullmatch(r'[A-Z]', w['text'])]
            nums = [w for w in words if re.fullmatch(r'\d{1,2}', w['text']) and 1 <= int(w['text']) <= 20]
            cx = lambda w: (w['x0'] + w['x1']) / 2
            pairs = {}
            for n in nums:   # the letter just above the number, in the same column
                best = None
                for L in letters:
                    dy = n['top'] - L['top']; dx = abs(cx(n) - cx(L))
                    if 0 < dy < 70 and dx < 28:
                        sc = dy + 2 * dx
                        if best is None or sc < best[0]:
                            best = (sc, L)
                if best:
                    L = best[1]; key = (round(cx(L)), round(L['top']))
                    if key not in pairs or pairs[key][1] > best[0]:
                        pairs[key] = (L['text'], best[0], int(n['text']), L)
            cells = sorted(pairs.values(), key=lambda p: cx(p[3]))
            # unnumbered letters in the same rows count towards the strip (they show which groups are there)
            rows = {round(p[3]['top'] / 6) for p in cells}
            allL = sorted([L for L in letters if round(L['top'] / 6) in rows or any(abs(L['top'] - p[3]['top']) < 40 for p in cells)], key=cx)
            cur, prev = [], None
            seq = []
            for L in allL:
                num = next((p[2] for p in cells if p[3] is L), None)
                if prev is not None and L['text'] <= prev:
                    if cur: seq.append(cur)
                    cur = []
                cur.append((L['text'], num, L)); prev = L['text']
            if cur: seq.append(cur)
            for s in seq:
                if sum(1 for x in s if x[1]) == 0 or len(s) < 3:
                    continue
                x0, x1 = min(x[2]['x0'] for x in s), max(x[2]['x1'] for x in s)
                below = [w['text'] for w in words if x0 - 40 <= cx(w) <= x1 + 40 and any(0 < w['top'] - x[2]['top'] < 120 for x in s)]
                out.append({'page': pi, 'cells': [(x[0], x[1]) for x in s], 'names': ' '.join(below), 'open': bool(re.search(r'order of your choos|your choice|your choices|own choice', text, re.I))})
    return out


def match_region(strip, R, registrant):
    best = None
    for rid, groups in R.items():
        letters = [c[0] for c in strip['cells']]
        if not all(L in groups for L in letters):
            continue
        nm = norm(strip['names'])
        score = sum(1 for L in letters if norm(groups[L]['name'])[:6] and norm(groups[L]['name'])[:6] in nm)
        one = [c[0] for c in strip['cells'] if c[1] == 1]
        own = norm(registrant)[:6]
        if one and own and own in norm(groups[one[0]]['name']):
            score += 3
        if best is None or score > best[0]:
            best = (score, rid)
    return best


def main():
    R = regions()
    pick = json.load(open(os.path.join(ROOT, 'raw/htv/lc_pick_2026.json')))
    out, unread = {}, []
    for key, regs in pick.items():
        rid, registrant = key.split('|', 1)
        got = None
        for reg in regs:
            path = os.path.join(ROOT, 'raw/htv/2026', f'{reg}.pdf')
            if not os.path.exists(path):
                continue
            try:
                ss = strips(path)
            except Exception as e:
                print('  error', reg, e); continue
            for s in ss:
                m = match_region(s, R, registrant)
                if not m or m[1] != rid:
                    continue
                order = [L for L, n in sorted([c for c in s['cells'] if c[1]], key=lambda c: c[1])]
                nums = sorted(c[1] for c in s['cells'] if c[1])
                ok = nums == list(range(1, len(nums) + 1))
                kind = 'open' if (len(order) == 1 and s['open']) else 'order' if ok and len(order) >= 2 else 'partial'
                cand = {'registration': reg, 'kind': kind, 'order': order, 'parties': [R[rid][L]['party'] for L in order], 'score': m[0]}
                if got is None or (cand['kind'] == 'order' and got['kind'] != 'order') or (cand['kind'] == got['kind'] and len(order) > len(got['order'])):
                    got = cand
            if got and got['kind'] == 'order':
                break
        if got:
            out[key] = got
        else:
            unread.append(key)
    json.dump({'cards': out, 'unread': unread}, open(os.path.join(ROOT, 'raw/htv/cards_vic2026_lc.json'), 'w'), indent=1)
    from collections import Counter
    print('read', len(out), Counter(v['kind'] for v in out.values()), 'unread', len(unread))
    for k in sorted(out):
        v = out[k]; print(f"  {k:<95} {v['kind']:<7} {' > '.join(v['parties'])}")
    print('unread:', unread)


if __name__ == '__main__':
    main()
