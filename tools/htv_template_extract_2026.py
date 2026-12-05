"""Read the multi-seat template sheets (statewide how-to-vote cards) panel by panel from the PDF text layer.
    python3 tools/htv_template_extract_2026.py REG PAGE [REG PAGE ...]  -> raw/htv/manual_reads_20261205/tpl_<reg>_p<page>.json
Each seat heading anchors a panel; the panel is the words below it in its column, down to the next heading in that column.
A line that starts with a number gives that candidate's number. Output per seat: {surname: number}, plus whether the numbers
form a full 1..N ordering of the seat's candidates. Every panel is also cropped (crops_tpl/) for checking by eye."""
import json, os, sys, re, pdfplumber
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
L = json.load(open(os.path.join(R, 'site/data/live/latest.json')))['contests']
SEATS = {cid: cid[4:].replace('-', ' ').upper().split() for cid in L}
OUT = os.path.join(R, 'raw/htv/manual_reads_20261205'); os.makedirs(os.path.join(OUT, 'crops_tpl'), exist_ok=True)
norm = lambda s: re.sub(r'[^A-Z]', '', s.upper())
args = sys.argv[1:]
for reg, pg in zip(args[::2], args[1::2]):
    page = pdfplumber.open(os.path.join(R, f'raw/htv/2026/{reg}.pdf')).pages[int(pg) - 1]
    ws = page.extract_words(extra_attrs=['size'])
    heads = []
    for i, w in enumerate(ws):
        for cid, toks in SEATS.items():
            seq = ws[i:i + len(toks)]
            if len(seq) == len(toks) and all(norm(a['text']) == norm(t) for a, t in zip(seq, toks)) and w['size'] >= float(os.environ.get('HMIN', 9)):
                heads.append((cid, w, max(a['x1'] for a in seq)))
    # keep the largest-font occurrence per seat (the panel heading)
    best = {}
    for cid, w, x1 in heads:
        if cid not in best or w['size'] > best[cid][0]['size']: best[cid] = (w, x1)
    hsz = sorted(v[0]['size'] for v in best.values())[len(best) // 2] if best else 0
    best = {c: v for c, v in best.items() if v[0]['size'] >= 0.85 * hsz}
    res = {}
    for cid, (h, hx1) in best.items():
        colx = [v[0]['x0'] for c, v in best.items() if c != cid and v[0]['x0'] > h['x0'] + 40 and abs(v[0]['top'] - h['top']) < 400]
        xr = min(colx, default=h['x0'] + 260) - 3
        below = [v[0]['top'] for c, v in best.items() if c != cid and abs(v[0]['x0'] - h['x0']) < 40 and v[0]['top'] > h['top'] + 5]
        yb = min(below, default=page.height) - 2
        pw = [w for w in ws if w['x0'] >= h['x0'] - 45 and w['x1'] <= xr + 2 and h['bottom'] < w['top'] < yb]
        lines = {}
        for w in pw: lines.setdefault(round(w['top'] / 4), []).append(w)
        cands = L[cid]['candidates']; got = {}
        ws_sorted = sorted(pw, key=lambda w: (w['top'], w['x0']))
        # pair each number with the candidate surname nearest to its right on (about) the same line
        nums = [w for w in pw if re.fullmatch(r'\d{1,2}', w['text'])]
        for n in nums:
            right = [w for w in pw if w['x0'] > n['x1'] - 1 and abs((w['top'] + w['bottom']) / 2 - (n['top'] + n['bottom']) / 2) < max(6, (n['bottom'] - n['top']) * 0.8) and not re.fullmatch(r'\d{1,2}', w['text'])]
            right.sort(key=lambda w: w['x0'])
            line = norm(''.join(w['text'] for w in right[:5]))
            ks = [c for c in cands if norm(c['surname']) and line.startswith(norm(c['surname'])[:8])]
            if not ks: ks = [c for c in cands if norm(c['surname'].split(' ')[0])[:5] and line.startswith(norm(c['surname'].split(' ')[0])[:5])]
            if len(ks) == 1: got[ks[0]['candidate_id']] = int(n['text'])
        vals = sorted(got.values()); full = len(got) == len(cands) and vals == list(range(1, len(cands) + 1))
        one = None   # the number 1 is often printed differently (a highlighted box) and missed: if exactly one candidate lacks a number and 2..N are all there, it is the 1
        if not full and len(got) == len(cands) - 1 and vals == list(range(2, len(cands) + 1)):
            one = next(c['candidate_id'] for c in cands if c['candidate_id'] not in got)
        res[cid] = {'numbers': got, 'full': full, 'one_missing': one, 'n': len(cands), 'box': [h['x0'] - 45, h['top'] - 4, xr, yb]}
        page.crop((max(0, h['x0'] - 45), max(0, h['top'] - 4), min(page.width, xr), min(page.height, yb))).to_image(resolution=200).save(os.path.join(OUT, 'crops_tpl', f'{reg}_{cid}.png'))
    json.dump(res, open(os.path.join(OUT, f'tpl_{reg}_p{pg}.json'), 'w'), indent=0)
    print(reg, pg, len(res), 'panels;', sum(v['full'] for v in res.values()), 'full orderings;', 'not full:', [c[4:] + f"({len(v['numbers'])}/{v['n']})" for c, v in res.items() if not v['full']][:40])
