"""Batch 92: h53 Thomastown, Victorian Socialists by booth (for André Brett's Bluesky thread). VEC count to 9:28 am Monday 30 Nov (latest_mon.json).
Map: every election-day booth in Thomastown and the seats around it, shaded by the Victorian Socialists' first-preference share; Thomastown white with a navy edge.
Panel: VS v Greens primaries, Thomastown and its neighbours; the Epping/Wollert booths against the rest of Thomastown and against 2022 at the same venues."""
import json, gzip, math
import cards
from cards import card, seatmap, NAVY, INK, MUTED, LINE, COL
L = json.load(open('/tmp/claude-0/sp/latest_mon.json'))['contests']
X = json.load(open('/tmp/claude-0/sp/vsx.json'))
G = json.load(gzip.open('/tmp/claude-0/sp/eba/site/data/booths.json.gz')); GC = G['cols']
B26 = json.load(open('/tmp/claude-0/sp/eba/site/data/booth_geo_2026.json'))['booths']
NB = ['vic-thomastown', 'vic-kalkallo', 'vic-mill-park', 'vic-yan-yean', 'vic-greenvale', 'vic-broadmeadows', 'vic-bundoora', 'vic-preston']
geo = {}
for r in G['rows']:
    d = dict(zip(GC, r))
    if d['contest_id'] in NB and d['lat']: geo.setdefault(d['booth_id'], [d['lon'], d['lat']])
for k, v in B26.items():
    if k not in geo: geo[k] = [v[1], v[0]]
BINS = [(0, 4, '#ECE7DC'), (4, 7, '#C9C2B4'), (7, 10, '#948B7C'), (10, 13, '#5A5348'), (13, 100, '#141414')]
shade = lambda v: next(c for lo, hi, c in BINS if lo <= 100 * v < hi)
dots = []
for b in X['booths']:
    if b['type'] != 'ordinary' or b['cid'] not in NB or b['formal'] < 50: continue
    g = geo.get(b['bid'])
    if not g: continue
    dots.append((g[0], g[1], shade(b['vs']), 4.5 + math.sqrt(b['formal']) / 6))
dots.sort(key=lambda d: d[3], reverse=True)
# frame: Thomastown with room around it for the neighbouring booths
feats = json.load(gzip.open('/tmp/claude-0/sp/eba/site/data/boundary_vic_la_2022.geojson.gz'))['features']
me = next(f for f in feats if f['properties']['contest_id'] == 'vic-thomastown')
pts = [p for poly in (me['geometry']['coordinates'] if me['geometry']['type'] == 'MultiPolygon' else [me['geometry']['coordinates']]) for ring in poly for p in ring]
x0, x1, y0, y1 = min(p[0] for p in pts), max(p[0] for p in pts), min(p[1] for p in pts), max(p[1] for p in pts)
mx, my = (x1 - x0) * 0.40, (y1 - y0) * 0.24
box = (x0 - mx, x1 + mx, y0 - my, y1 + my)
labels = [(144.993, -37.598, 'Wollert', 14, 6), (145.034, -37.645, 'Epping', 12, 6), (145.036, -37.670, 'Lalor', 12, 6), (145.0, -37.691, 'Thomastown', 4, 4), (145.045, -37.712, 'Preston', 12, 0)]
mp = seatmap('vic_la_2022', 'vic-thomastown', dots, labels, W=540, H=800, pad=8, box=box)
S = X['seats']
def bar(cid, hl=False):
    s = S[cid]; m = 0.22
    return (f'<div class="sr{" hl" if hl else ""}"><span>{s["name"]}</span><div class="t"><i style="width:{100 * s["vs"] / m:.1f}%;background:{COL["VSP"]}"></i></div><b>{100 * s["vs"]:.1f}</b>'
            f'<div class="t"><i style="width:{100 * s["grn"] / m:.1f}%;background:{COL["GRN"]}"></i></div><b class="g">{100 * s["grn"]:.1f}</b></div>')
T = [b for b in X['booths'] if b['cid'] == 'vic-thomastown' and b['type'] == 'ordinary']
N = [b for b in T if 'Epping' in b['name'] or 'Wollert' in b['name']]; R = [b for b in T if b not in N]
w = lambda Lb, k: sum(b[k] * b['formal'] for b in Lb) / sum(b['formal'] for b in Lb)
Nm = [b for b in N if b['v22'] is not None]; Rm = [b for b in R if b['v22'] is not None]
import math as _m
geoN = [(b['lat'], b['lon']) for b in N if b['lat']]
dist = lambda a: min(111 * _m.hypot(a['lat'] - la, (a['lon'] - lo) * _m.cos(_m.radians(la))) for la, lo in geoN)
NBR = [b for b in X['booths'] if b['type'] == 'ordinary' and b['cid'] != 'vic-thomastown' and b['lat'] and dist(b) < 3]
stat = lambda big, lab, sub: f'<div class="st"><b>{big}</b><span>{lab}</span><em>{sub}</em></div>'
side = (f'<div class="side"><h5>Victorian Socialists v Greens, first preferences</h5><div class="kk"><i style="background:{COL["VSP"]}"></i>Socialists <i style="background:{COL["GRN"]}"></i>Greens</div>'
        + bar('vic-thomastown', True) + ''.join(bar(c) for c in NB[1:])
        + '<h5 style="margin-top:14px">Election-day booths</h5>'
        + stat(f'{100 * w(N, "vs"):.1f}%', f'Epping and Wollert ({len(N)} booths)', f'same venues in 2022: {100 * w(Nm, "v22"):.1f}%')
        + stat(f'{100 * w(R, "vs"):.1f}%', f'Lalor and Thomastown ({len(R)} booths)', f'same venues in 2022: {100 * w(Rm, "v22"):.1f}%')
        + stat(f'{100 * w(NBR, "vs"):.1f}%', f'Neighbouring seats’ booths within 3 km ({len(NBR)})', 'Mill Park and Bundoora')
        + '</div>')
key = ''.join(f'<span><i style="background:{c}"></i>{lo}{"–" + str(hi) if hi < 100 else "+"}%</span>' for lo, hi, c in BINS)
vis = (f'<div class="wrap"><div class="mapc">{mp}<div class="mk">{key}</div></div>{side}</div>'
       '<div class="fine">VEC count to 9:28 am Monday. Election-day booths, sized by formal votes; Thomastown in white. 2022: the same polling venues.</div>')
CSS = (f'.vis{{margin:16px 0 6px;justify-content:flex-start}}.wrap{{display:flex;gap:22px;align-items:flex-start}}.mapc{{flex:0 0 480px}}.mapc svg{{width:480px!important;height:auto!important}}'
       f'.mk{{display:flex;gap:12px;flex-wrap:wrap;font-size:15px;color:{INK};margin-top:8px}}.mk i{{display:inline-block;width:14px;height:14px;border-radius:50%;margin-right:5px;vertical-align:-2px;border:1px solid rgba(27,43,75,.35)}}'
       f'.side{{flex:1;min-width:0}}h5{{font-size:14px;font-weight:800;color:{MUTED};text-transform:uppercase;letter-spacing:.03em;margin:0 0 6px}}.kk{{font-size:15px;color:{INK};margin-bottom:6px}}.kk i{{display:inline-block;width:14px;height:10px;border-radius:2px;margin:0 5px 0 0}}.kk i+i,.kk i:nth-of-type(2){{margin-left:12px}}'
       f'.sr{{display:grid;grid-template-columns:118px 1fr 36px 1fr 36px;gap:6px;align-items:center;margin-top:5px}}.sr span{{font-size:15.5px;font-weight:700;color:{INK};white-space:nowrap}}.sr.hl span{{color:{NAVY};font-weight:800}}'
       f'.sr .t{{height:11px;background:#F1EDE4;border-radius:3px;position:relative}}.sr .t i{{position:absolute;left:0;top:0;bottom:0;border-radius:3px}}.sr b{{font-size:14px;text-align:right;color:{INK};font-variant-numeric:tabular-nums}}.sr b.g{{color:{MUTED};font-weight:600}}'
       f'.sr.hl{{background:#fff;border:1px solid {LINE};border-radius:10px;padding:5px 8px;margin-left:-9px;margin-right:-9px}}'
       f'.st{{background:#fff;border:1px solid {LINE};border-radius:12px;padding:6px 10px;margin-top:5px}}.st b{{display:block;font-size:25px;font-weight:800;color:{NAVY};line-height:1}}.st span{{display:block;font-size:16px;font-weight:700;color:{INK};margin-top:4px}}.st em{{display:block;font-style:normal;font-size:14.5px;color:{MUTED};margin-top:2px}}')
card('h53_thomastown_vs', 'Thomastown’s north', 'Where did the Victorian Socialists do best outside the inner north?',
     f'Thomastown’s Epping and Wollert booths: <b>{100 * w(N, "vs"):.1f}%</b>, up from {100 * w(Nm, "v22"):.1f}% at the same venues in 2022. Booths next door in neighbouring seats: {100 * w(NBR, "vs"):.1f}%.',
     vis, 'Every booth, every count.', foot_a='Live at', h1=70, css=CSS)
cards.done()
