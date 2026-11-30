"""Batch 107: h69 'Dropped, but still on the ballot: 2026' (closes the loop on u01, 14 Nov). Yardstick: each dropped candidate's share at election-day
polling places against their party's upper-house share at the same places, same day; expected = upper-house share x the party's typical
lower/upper ratio in every other seat where it stood (dis26a.py). Maps: booth-level gap (lower minus upper, points). Feed fetched 12:05 UK 30 Nov."""
import json, gzip, re, math, collections
import cards
from cards import card, NAVY, INK, MUTED, LINE, COL
LA = json.load(open('/mnt/user-data/uploads/Election Analyser/site/data/live/latest.json'))['contests']
LC = json.load(open('/mnt/user-data/uploads/Election Analyser/site/data/live/lc_latest.json'))['regions']
GEO = json.load(open('/tmp/claude-0/sp/eba/site/data/booth_geo_2026.json'))['booths']
FE = {f['properties']['contest_id']: f for f in json.load(gzip.open('/tmp/claude-0/sp/eba/site/data/boundary_vic_la_2022.geojson.gz'))['features']}
A = json.load(open('/tmp/claude-0/sp/dis26a.json'))
_B = json.load(gzip.open('/tmp/claude-0/sp/eba/site/data/booths.json.gz')); _i = _B['cols']
B22 = {}
for r in _B['rows']:
    b = dict(zip(_i, r))
    if b['election_id'] == 'vic2022' and b['lat'] is not None: B22.setdefault((b['contest_id'], re.sub(r'[^a-z0-9]', '', b['booth_name'].lower())), [b['lat'], b['lon']])
nk = lambda s: re.sub(r'[^a-z0-9]', '', s.lower()); g = lambda p: 'COAL' if p in ('LIB', 'NAT') else p
byname = collections.defaultdict(list)
for r in LC.values():
    G = {x['group_id']: g(x['party'] or 'OTH') for x in r['groups']}
    for b in r['booths'].values():
        if b.get('type') == 'ordinary' and b.get('fp'):
            d = collections.Counter(); [d.update({G.get(k, 'OTH'): v}) for k, v in b['fp'].items()]; byname[nk(b['name'])].append(d)
def smap(cid, p, W=270, H=190):
    c = LA[cid]; P = {x['candidate_id']: g(x['party']) for x in c['candidates']}; pts = []
    for b in c['booths'].values():
        k = nk(b['name']); ll = GEO.get(b['booth_id']) or B22.get((cid, k))
        if b.get('type') != 'ordinary' or not b.get('fp') or len(byname.get(k, [])) != 1 or not ll: continue
        la = collections.Counter(); [la.update({P[kk]: v}) for kk, v in b['fp'].items()]; lc = byname[k][0]
        if sum(la.values()) < 50 or not sum(lc.values()): continue
        pts.append((ll[1], ll[0], 100 * la[p] / sum(la.values()) - 100 * lc[p] / sum(lc.values()), sum(la.values())))
    geom = FE[cid]['geometry']; polys = geom['coordinates'] if geom['type'] == 'MultiPolygon' else [geom['coordinates']]
    xs = [x for poly in polys for x, y in poly[0]]; ys = [y for poly in polys for x, y in poly[0]]
    k = math.cos(math.radians(sum(ys) / len(ys))); x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    sc = min((W - 16) / ((x1 - x0) * k), (H - 16) / (y1 - y0)); ox = (W - (x1 - x0) * k * sc) / 2; oy = (H - (y1 - y0) * sc) / 2
    fx = lambda x: ox + (x - x0) * k * sc; fy = lambda y: oy + (y1 - y) * sc
    d = ''.join('M' + 'L'.join(f'{fx(x):.1f},{fy(y):.1f}' for x, y in ring) + 'Z' for poly in polys for ring in poly[:1])
    s = f'<svg viewBox="0 0 {W} {H}" width="100%"><path d="{d}" fill="#EFEBE1" stroke="#C9C1B1" stroke-width="1.2"/>'
    for x, y, gap, n in sorted(pts, key=lambda t: -t[3]):
        col = '#C0392B' if gap < -1 else ('#2A62C9' if gap > 1 else '#9A9384'); a = min(1, 0.35 + abs(gap) / 10)
        s += f'<circle cx="{fx(x):.1f}" cy="{fy(y):.1f}" r="{4 + 7 * math.sqrt(n / 2500):.1f}" fill="{col}" fill-opacity="{a:.2f}" stroke="#fff" stroke-width="1"/>'
    return s + '</svg>', len(pts)
SEATS = [('vic-williamstown', 'COAL', 'Williamstown', 'Paul Lindemann', 'Liberal', 'LIB', COL['LIB'], 'lowest of 88 seats', 'dropped 11 Nov'),
         ('vic-preston', 'ONP', 'Preston', 'Franco Guardiani', 'One Nation', 'ONP', COL['ONP'], '5th lowest of 88', 'dropped 10 Nov'),
         ('vic-bendigo-west', 'FFP', 'Bendigo West', 'Christos Harisopoulos', 'Family First', 'FFP', '#7B4FA8', 'about normal', 'dropped ~19 Nov')]
tot = collections.Counter(); TT = 0
for c in LA.values():
    for x in c['candidates']: tot[x['party']] += x['fp_votes'] or 0; TT += x['fp_votes'] or 0
state = {p: 100 * tot[p] / TT for p in ('LIB', 'ONP', 'FFP')}
def hb(lab, v, mx, col, hatch=False, strong=False):
    st = (f'background:repeating-linear-gradient(135deg,#fff 0 5px,#EFEBE1 5px 10px);border:1.5px solid {col}' if hatch else f'background:{col}' + ('' if strong else ';opacity:.45'))
    return f'<div class="br"><span class="{"st" if strong else ""}">{lab}</span><div class="bt"><i style="width:{100 * v / mx:.1f}%;{st}"></i></div><b class="{"st" if strong else ""}">{v:.1f}%</b></div>'
boxes = ''
for k, (cid, p, seat, who, party, pcode, col, note, when) in enumerate(SEATS):
    a = A[cid]; svg, n = smap(cid, p)
    cand = next(x for x in LA[cid]['candidates'] if who.split()[-1].lower() in x['name'].lower())
    seatfp = float(cand['pct'][:-1]); mx = max(a['exp'], a['la'], state[pcode], seatfp, a['lc']) * 1.08
    bars = ('<div class="sub">At election-day booths</div>' + hb(f'{party} could expect', a['exp'], mx, col, hatch=True) + hb(f'{who.split()[-1]} got', a['la'], mx, col, strong=True)
            + '<div class="sub">For comparison</div>' + hb(f'{who.split()[-1]}, all votes', seatfp, mx, col) + hb(f'{party}, statewide', state[pcode], mx, col))
    right = (f'<div class="bars">{bars}</div><div class="kp"><b>{a["kept"]:.0f}%</b><span>kept</span><em>of what {party} could expect</em><i>{note}</i></div>')
    m = f'<div class="mp">{svg}</div>'
    inner = (m + right) if k != 1 else (right + m)
    boxes += (f'<div class="bx" style="border-left:7px solid {col}"><div class="hd"><b>{seat}</b><span style="color:{col}">{who}</span><small>on the ballot as {party} · {when}</small></div>'
              f'<div class="in {"rev" if k == 1 else ""}">{inner}</div></div>')
# past cases strip
PAST = [('Scullin', 114), ('Wills', 97), ('Calwell', 97), ('Lalor', 91), ('Isaacs', 82), ('Yan Yean', 73), ('Melbourne', 66), ('Sandringham', 47)]
fx = lambda v: 3 + (v - 40) / (120 - 40) * 94
strip = '<div class="sp"><div class="sl"><b>Kept: % of their party’s vote</b><span>grey dots: eight earlier Victorian cases, 2016 to 2019</span></div><div class="ax">'
strip += ''.join(f'<i class="pd" style="left:{fx(v):.1f}%"></i>' for n, v in PAST)
strip += f'<u style="left:{fx(86):.1f}%"></u><em style="left:{fx(86):.1f}%">past median 86%</em>'
for cid, p, seat, who, party, pcode, col, note, when in SEATS:
    v = A[cid]['kept']; strip += f'<i class="nw" style="left:{fx(v):.1f}%;background:{col}"></i><s style="left:{fx(v):.1f}%;color:{col};bottom:{30 if seat == "Preston" else 12}px;transform:translateX({"-5%" if seat == "Preston" else "-50%"})">{seat.split()[0]} {v:.0f}%</s>'
strip += ''.join(f'<small style="left:{fx(t):.1f}%">{t}%</small>' for t in (50, 75, 100)) + '</div></div>'
vis = (strip + boxes
       + '<div class="fine">Kept = what he got ÷ what his party could expect. “Could expect”: the party’s upper-house vote at the same election-day booths in that electorate (same voters, same day), adjusted by its usual lower-to-upper-house gap elsewhere. Map dots: booths where he ran behind his party’s upper-house vote in red. '
       'Earlier cases used a previous-election yardstick (Williamstown and Bendigo West: 72% on it). VEC count to Monday night.</div>')
CSS = (f'.vis{{margin:6px 0 4px}}.sp{{display:grid;grid-template-columns:270px 1fr;gap:12px;align-items:center;background:#fff;border:1px solid {LINE};border-radius:14px;padding:8px 16px 8px;margin-bottom:8px}}'
       f'.sl b{{display:block;font-size:16px;color:{NAVY}}}.sl span{{font-size:12.5px;color:{MUTED}}}.ax{{position:relative;height:70px;border-bottom:2px solid #E6E0D4;margin-bottom:14px}}'
       f'.ax i{{position:absolute;bottom:-7px;width:12px;height:12px;border-radius:50%;transform:translateX(-50%)}}.ax .pd{{background:#B9B2A4}}.ax .nw{{width:16px;height:16px;bottom:-9px;border:2px solid #fff}}'
       f'.ax u{{position:absolute;bottom:-6px;top:22px;border-left:2px dashed {NAVY}}}.ax em{{position:absolute;top:-2px;transform:translateX(-50%);font-style:normal;font-size:12.5px;font-weight:800;color:{NAVY}}}'
       f'.ax s{{position:absolute;bottom:12px;transform:translateX(-50%);text-decoration:none;font-size:12px;font-weight:800}}.ax small{{position:absolute;bottom:-26px;transform:translateX(-50%);font-size:11.5px;color:{MUTED}}}'
       f'.bx{{background:#fff;border:1px solid {LINE};border-radius:14px;padding:8px 16px 8px;margin-bottom:8px}}.hd{{display:flex;align-items:baseline;gap:10px;flex-wrap:wrap}}.hd b{{font-size:23px;color:{NAVY}}}.hd span{{font-size:16px;font-weight:800}}.hd small{{font-size:13px;color:{MUTED}}}'
       f'.in{{display:grid;grid-template-columns:250px 1fr 130px;gap:14px;align-items:center}}.in.rev{{grid-template-columns:1fr 130px 250px}}.mp svg{{display:block}}'
       f'.br{{display:grid;grid-template-columns:185px 1fr 54px;gap:8px;align-items:center;margin:4px 0}}.br span{{font-size:13.5px;color:{MUTED}}}.br span.st{{color:{NAVY};font-weight:800}}'
       f'.bt{{height:16px}}.bt i{{display:block;height:100%;border-radius:4px;box-sizing:border-box}}.br b{{font-size:14.5px;color:{MUTED};text-align:right}}.br b.st{{color:{NAVY};font-size:16px}}.sep{{border-top:1px dashed {LINE};margin:5px 0}}.sub{{font-size:11.5px;font-weight:800;color:{MUTED};text-transform:uppercase;letter-spacing:.04em;margin-top:4px}}'
       f'.kp{{text-align:center}}.kp b{{display:block;font-size:38px;font-weight:800;color:{NAVY};line-height:1}}.kp span{{font-size:14px;color:{MUTED};font-weight:700}}.kp em{{display:block;font-style:normal;font-size:12px;color:{INK};margin-top:2px;line-height:1.25}}.kp i{{display:block;font-style:normal;font-size:12px;font-weight:700;color:{MUTED};margin-top:3px}}.fine{{margin-top:4px;font-size:12.5px}}')
card('h69_dropped_2026', 'Dropped, but still on the ballot', 'Three were dropped after the papers were printed. How did they go?',
     'Name and party stay on the ballot, so dropped candidates typically keep their party’s vote, minus about 14%.<br><b>Lindemann kept the least.</b>',
     vis, 'Who’s on your ballot paper?', foot_a='See it at', h1=62, css=CSS + '.q{font-size:26px}.a{font-size:23px}')
cards.done()
