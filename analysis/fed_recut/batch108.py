"""Batch 108: h70 Melbourne's west. Left: Atlas projected winner after preferences (rows_live_1242.json: projectSeat on the feed fetched 12:42 UTC
30 Nov, VEC count to Monday night; Williamstown uses the VEC's 3CP count). Right: Greens first-preference change v 2022 (counted so far; 2022 shares
of formal votes). Table: both, plus Labor's change."""
import json, gzip, math, collections
import cards
from cards import card, NAVY, INK, MUTED, LINE, COL
R = {x['cid']: x for x in json.load(open('/tmp/claude-0/sp/rows_live_1242.json'))}
FE = {f['properties']['contest_id']: f for f in json.load(gzip.open('/tmp/claude-0/sp/eba/site/data/boundary_vic_la_2022.geojson.gz'))['features']}
L = json.load(open('/tmp/claude-0/sp/eba/site/data/live/latest.json'))['contests']
cp = json.load(gzip.open('/tmp/claude-0/sp/eba/site/data/contest_party.json.gz')); P22 = collections.defaultdict(collections.Counter)
for r in cp['rows']:
    if r[0] == 'vic2022' and r[2] != 'INFORMAL': P22[r[1]][r[2]] += r[3]
WEST = ['vic-footscray', 'vic-williamstown', 'vic-laverton', 'vic-st-albans', 'vic-niddrie', 'vic-point-cook', 'vic-werribee', 'vic-tarneit', 'vic-kororoit', 'vic-sydenham', 'vic-melton']
g = lambda p: 'LIB' if p in ('LIB', 'NAT') else p
def chg(c, p):
    d = collections.Counter(); [d.update({x['party']: x['fp_votes'] or 0}) for x in L[c]['candidates']]; t = sum(d.values()); t22 = sum(P22[c].values())
    return 100 * d[p] / t, 100 * d[p] / t - 100 * P22[c][p] / t22
W, H = 460, 400
pts = [(x, y) for c in WEST for poly in (FE[c]['geometry']['coordinates'] if FE[c]['geometry']['type'] == 'MultiPolygon' else [FE[c]['geometry']['coordinates']]) for x, y in poly[0]]
x0, x1 = min(p[0] for p in pts), max(p[0] for p in pts); y0, y1 = min(p[1] for p in pts), max(p[1] for p in pts)
k = math.cos(math.radians((y0 + y1) / 2)); sc = min((W - 10) / ((x1 - x0) * k), (H - 10) / (y1 - y0))
ox = (W - (x1 - x0) * k * sc) / 2; oy = (H - (y1 - y0) * sc) / 2
fx = lambda x: ox + (x - x0) * k * sc; fy = lambda y: oy + (y1 - y) * sc
GSTEP = [(2, '#DCEFE0'), (4, '#B5DFC0'), (6, '#7FC795'), (8, '#3FA35F'), (99, '#1F7A3E')]
gcol = lambda v: next(c for t, c in GSTEP if v < t)
def smap(fill, txt):
    s = f'<svg viewBox="0 0 {W} {H}" width="100%">'; lab = ''
    for c in WEST:
        geom = FE[c]['geometry']; polys = geom['coordinates'] if geom['type'] == 'MultiPolygon' else [geom['coordinates']]
        d = ''.join('M' + 'L'.join(f'{fx(x):.1f},{fy(y):.1f}' for x, y in poly[0]) + 'Z' for poly in polys)
        s += f'<path d="{d}" fill="{fill(c)}" stroke="#fff" stroke-width="2"/>'
        big = max(polys, key=lambda q: len(q[0]))[0]; cx = sum(fx(x) for x, y in big) / len(big); cy = sum(fy(y) for x, y in big) / len(big)
        t = txt(c)
        if t: lab += f'<text x="{cx:.0f}" y="{cy + 5:.0f}" text-anchor="middle" font-size="15" font-weight="800" fill="#fff" stroke="rgba(0,0,0,.4)" stroke-width="3" paint-order="stroke">{t}</text>'
    return s + lab + '</svg>'
SHORT = {'vic-melton': 'Melton', 'vic-werribee': 'Werribee', 'vic-tarneit': 'Tarneit', 'vic-kororoit': 'Kororoit', 'vic-sydenham': 'Sydenham', 'vic-point-cook': 'Point Cook'}
m1 = smap(lambda c: COL[g(R[c]['pair'][0][1])], lambda c: SHORT.get(c, ''))
m2 = smap(lambda c: gcol(chg(c, 'GRN')[1]), lambda c: f'{chg(c, "GRN")[1]:+.0f}')
cnt = collections.Counter(g(R[c]['pair'][0][1]) for c in WEST); assert cnt == {'LIB': 7, 'GRN': 2, 'ALP': 2}, cnt
rows = ''
for c in WEST:
    w = R[c]['pair'][0]; p = g(w[1]); gs, gc = chg(c, 'GRN'); ac = chg(c, 'ALP')[1]
    rows += (f'<tr><td><b>{L[c]["name"]}</b></td><td><span class="dot" style="background:{COL[p]}"></span>{w[0]} {w[2]:.0f}%</td>'
             f'<td class="n">{gs:.1f}%</td><td class="n" style="color:{COL["GRN"]}">{gc:+.1f}</td><td class="n" style="color:{COL["ALP"]}">{ac:+.1f}</td></tr>')
gk = ''.join(f'<i style="background:{c}"></i>' for t, c in GSTEP)
vis = (f'<div class="two"><div class="pn"><div class="pt">Projected winner<span>after preferences</span></div>{m1}'
       f'<div class="ky"><b style="background:{COL["GRN"]}"></b>Greens <b style="background:{COL["ALP"]}"></b>Labor <b style="background:{COL["LIB"]}"></b>Liberal</div></div>'
       f'<div class="pn"><div class="pt">Greens first preferences<span>change since 2022, points</span></div>{m2}'
       f'<div class="ky gk">{gk}<em>0</em><em>+2</em><em>+4</em><em>+6</em><em>+8</em></div></div></div>'
       f'<table class="tb"><tr><th>Seat</th><th>Projected winner</th><th>Greens</th><th>Greens ±</th><th>Labor ±</th></tr>{rows}</table>'
       '<div class="fine">Projections include the votes still to come, from the VEC count to Monday night; Williamstown’s uses the VEC’s three-way count. '
       'First preferences counted so far, v 2022 on the same boundaries. Estimates, not results: Laverton and St Albans are close.</div>')
CSS = (f'.vis{{margin:10px 0 6px}}.two{{display:grid;grid-template-columns:1fr 1fr;gap:12px}}.pn{{background:#fff;border:1px solid {LINE};border-radius:14px;padding:10px 12px 8px}}'
       f'.pt{{font-size:19px;font-weight:800;color:{NAVY}}}.pt span{{font-size:14px;font-weight:500;color:{MUTED};margin-left:8px}}'
       f'.ky{{font-size:14px;color:{INK};display:flex;align-items:center;gap:6px;margin-top:2px}}.ky b{{display:inline-block;width:12px;height:12px;border-radius:3px;margin-left:6px}}'
       f'.gk{{display:grid;grid-template-columns:repeat(5,1fr);gap:2px;font-size:12.5px;color:{MUTED}}}.gk i{{height:10px;border-radius:2px}}.gk em{{font-style:normal}}'
       f'.tb{{width:100%;border-collapse:collapse;margin-top:10px;font-size:15.5px;color:{INK};background:#fff;border:1px solid {LINE};border-radius:12px}}'
       f'.tb th{{font-size:13px;color:{MUTED};text-align:left;padding:5px 10px;font-weight:600}}.tb td{{padding:3px 10px;border-top:1px solid {LINE}}}.tb td.n,.tb th:nth-child(n+3){{text-align:right;font-variant-numeric:tabular-nums}}'
       f'.tb b{{color:{NAVY}}}.dot{{display:inline-block;width:10px;height:10px;border-radius:50%;margin-right:7px}}.fine{{margin-top:8px}}')
card('h70_west', 'Green inside, blue outside', 'What happened to Labor’s west?',
     'Labor won all 11 in 2022. Our projection: Greens take the inner two, Liberals seven further out. The Greens’ own vote barely grew there: <b>Labor’s fall did it</b>.',
     vis, 'Every booth, every count.', foot_a='Live at', h1=74, css=CSS + '.a{font-size:26px}')
cards.done()
