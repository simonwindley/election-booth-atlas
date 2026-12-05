"""Crop each missing card's ballot panel for reading by eye (raw/htv/missing_2026.json from tools/htv_missing_2026.py).
    python3 tools/htv_crops_2026.py START END
Finds the seat's candidate surnames on the best page (pdfplumber words), takes the tightest cluster, pads it and renders at 200 dpi.
Image-only pages are rendered whole. Writes raw/htv/manual_reads_20261205/crops/<cid>__<owner>.png and updates missing_2026.json with the crop."""
import json, os, sys, statistics, pdfplumber
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
M = os.path.join(R, 'raw/htv/missing_2026.json'); m = json.load(open(M))
L = json.load(open(os.path.join(R, 'site/data/live/latest.json')))['contests']
OUT = os.path.join(R, 'raw/htv/manual_reads_20261205/crops'); os.makedirs(OUT, exist_ok=True)
a, b = int(sys.argv[1]), int(sys.argv[2])
norm = lambda s: ''.join(ch for ch in s.upper() if ch.isalpha())
for x in m[a:b]:
    if not x.get('best') or x.get('crop'): continue
    _, reg, pg, *_ = x['best']
    with pdfplumber.open(os.path.join(R, f'raw/htv/2026/{reg}.pdf')) as pdf:
        page = pdf.pages[pg - 1]
        words = page.extract_words(keep_blank_chars=False)
        sur = [norm(k['surname'].split(' ')[0].split('-')[0]) for k in L[x['cid']]['candidates']]
        occ = {s: [w for w in words if norm(w['text']).startswith(s) and len(s) >= 3] for s in sur}
        pts = [o for s in sur for o in occ[s]]
        box = None
        if pts:
            # anchor: the occurrence set of the owner's seat - choose for each surname the occurrence nearest the median of all hits of rarer names
            rare = sorted([s for s in sur if occ[s]], key=lambda s: len(occ[s]))
            ax = statistics.median([w['x0'] for s in rare[:3] for w in occ[s]]); ay = statistics.median([w['top'] for s in rare[:3] for w in occ[s]])
            chosen = [min(occ[s], key=lambda w: (w['x0'] - ax) ** 2 + (w['top'] - ay) ** 2) for s in sur if occ[s]]
            x0 = min(w['x0'] for w in chosen); x1 = max(w['x1'] for w in chosen); t = min(w['top'] for w in chosen); bt = max(w['bottom'] for w in chosen)
            if (x1 - x0) < page.width * 0.6 and (bt - t) < page.height * 0.8:
                box = (max(0, x0 - 70), max(0, t - 40), min(page.width, x1 + 90), min(page.height, bt + 30))
        im = (page.crop(box) if box else page).to_image(resolution=200 if box else 110)
        fn = f"{x['cid']}__{x['owner']}.png"; im.save(os.path.join(OUT, fn))
        x['crop'] = {'file': fn, 'reg': reg, 'page': pg, 'box': box, 'found': len(chosen) if pts else 0, 'of': len(sur)}
json.dump(m, open(M, 'w'), indent=0)
print('done', a, b, sum(1 for x in m if x.get('crop')))
