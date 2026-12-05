"""Re-crop the missing cards that sit on multi-seat template pages (statewide 'MEHTVC' sheets): anchor on the seat's heading, not the names.
    python3 tools/htv_crops_tpl_2026.py START END"""
import json, os, sys, pdfplumber
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
M = os.path.join(R, 'raw/htv/missing_2026.json'); m = json.load(open(M))
L = json.load(open(os.path.join(R, 'site/data/live/latest.json')))['contests']
OUT = os.path.join(R, 'raw/htv/manual_reads_20261205/crops')
SEATS = {cid: cid[4:].replace('-', ' ').upper().split() for cid in L}
a, b = int(sys.argv[1]), int(sys.argv[2])
def heads(words):
    out = {}
    for i, w in enumerate(words):
        for cid, toks in SEATS.items():
            if w['text'].upper().strip(',') == toks[0] and all(i + j < len(words) and words[i + j]['text'].upper().strip(',') == t for j, t in enumerate(toks)):
                out.setdefault(cid, []).append(w)
    return out
for x in m[a:b]:
    if not x.get('best'): continue
    _, reg, pg, *_ = x['best']
    with pdfplumber.open(os.path.join(R, f'raw/htv/2026/{reg}.pdf')) as pdf:
        page = pdf.pages[pg - 1]; words = page.extract_words()
        H = heads(words)
        if len(H) < 5 or x['cid'] not in H: continue        # not a multi-seat template (or the heading isn't in the text): keep the earlier crop
        h = max(H[x['cid']], key=lambda w: w.get('bottom', 0) - w.get('top', 0))   # the biggest occurrence = the panel heading
        hh = h['bottom'] - h['top']
        below = [w for ws in H.values() for w in ws if abs(w['x0'] - h['x0']) < 60 and w['top'] > h['bottom'] + 5 and (w['bottom'] - w['top']) > 0.8 * hh]
        right = [w for ws in H.values() for w in ws if w['x0'] > h['x0'] + 60 and abs(w['top'] - h['top']) < 200 and (w['bottom'] - w['top']) > 0.8 * hh]
        y1 = min([w['top'] for w in below], default=h['top'] + 300) - 2; x1 = min([w['x0'] for w in right], default=h['x0'] + 240) - 2
        box = (max(0, h['x0'] - 45), max(0, h['top'] - 6), min(page.width, max(x1, h['x0'] + 120)), min(page.height, max(y1, h['top'] + 80)))
        fn = f"{x['cid']}__{x['owner']}.png"; page.crop(box).to_image(resolution=220).save(os.path.join(OUT, fn))
        x['crop'] = {'file': fn, 'reg': reg, 'page': pg, 'box': box, 'tpl': True}
json.dump(m, open(M, 'w'), indent=0)
print('done', a, b, sum(1 for x in m if (x.get('crop') or {}).get('tpl')))
