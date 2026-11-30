"""Batch 112: h74 home-town hero, 2026 (closes the loop on t13c_hometown, which found independents keep about half their vote 20 km from their best
booth). Benambra: Lachie McKeeman (IND) first preferences by election-day booth (feed 12:42 UTC 30 Nov, VEC count to 9:25 pm Monday), booths with
80+ formal votes; distance from his best booth (Wooragee). Projection from rows_live_1242.json."""
import json, gzip, re, math, collections
import cards
from cards import card, seatmap, NAVY, INK, MUTED, LINE, COL
nk = lambda s: re.sub(r'[^a-z0-9]', '', (s or '').lower())
B = json.load(gzip.open('/tmp/claude-0/sp/eba/site/data/booths.json.gz')); i = B['cols']; c22 = {}
for r in B['rows']:
    d = dict(zip(i, r))
    if d['election_id'] == 'vic2022' and d['lat']: c22[(d['contest_id'], nk(d['booth_name']))] = (d['lat'], d['lon'])
GEO = json.load(open('/tmp/claude-0/sp/eba/site/data/booth_geo_2026.json'))['booths']
L = json.load(open('/tmp/claude-0/sp/eba/site/data/live/latest.json'))['contests']
R = {x['cid']: x for x in json.load(open('/tmp/claude-0/sp/rows_live_1242.json'))}
cid = 'vic-benambra'; c = L[cid]; me = [x for x in c['candidates'] if x['surname'] == 'Mckeeman'][0]
pts = []
for b in c['booths'].values():
    if b['type'] != 'ordinary' or not b.get('fp'): continue
    t = sum(b['fp'].values()); ll = GEO.get(b['booth_id']) or c22.get((cid, nk(b['name'])))
    if t < 80 or not ll: continue
    pts.append((ll[0], ll[1], 100 * b['fp'].get(me['candidate_id'], 0) / t, t, b['name']))
best = max(pts, key=lambda p: p[2])
dist = lambda p: 111 * math.hypot(p[0] - best[0], (p[1] - best[1]) * math.cos(math.radians(best[0])))
BINS = [('Within 10 km', 0, 10), ('10–25 km', 10, 25), ('25–50 km', 25, 50), ('Over 50 km', 50, 999)]
bv = []
for lab, a, z in BINS:
    sel = [p for p in pts if a <= dist(p) < z]; v = sum(p[2] * p[3] for p in sel) / sum(p[3] for p in sel); bv.append((lab, v, len(sel)))
assert best[4] == 'Wooragee' and round(bv[0][1], 1) == 53.7 and round(bv[3][1], 1) == 21.6, (best, bv)
RAMP = [(25, '#E5DDF0'), (35, '#C2AEDB'), (45, '#9878C2'), (101, '#5B3A93')]
col = lambda v: next(k for t, k in RAMP if v < t)
dots = [(p[1], p[0], col(p[2]), 5 + 9 * math.sqrt(p[3] / 1500)) for p in sorted(pts, key=lambda p: -p[3])]
labs = []
for nm, dx, dy in (('Beechworth', -10, 26), ('Yackandandah', 60, 22), ('Corryong', -10, -16), ('Wodonga', 0, -18), ('Wooragee', 0, -18)):
    p = next((q for q in pts if q[4] == nm), None)
    if p: labs.append((p[1], p[0], f'{nm} {p[2]:.0f}%', dx, dy))
smap = seatmap('vic_la_2022', cid, dots, labs, W=952, H=430, pad=20)
mx = 60
bars = ''.join(f'<div class="dr"><span>{lab}<small>{n} booths</small></span><div class="dt"><i style="width:{100 * v / mx:.1f}%"></i></div><b>{v:.0f}%</b></div>' for lab, v, n in bv)
pr = R[cid]['pair']
vis = (f'<div class="card mp">{smap}<div class="lg">' + ''.join(f'<span><i style="background:{k}"></i>{lab}</span>' for lab, k in zip(['under 25%', '25–35', '35–45', '45%+'], [k for t, k in RAMP])) + '</div></div>'
       f'<div class="row2"><div class="card dc"><div class="h3">McKeeman’s share, by distance from his best booth</div>{bars}'
       f'<div class="nt">Over 25 km out he keeps a bit over half of his home-patch share; past 50 km, two-fifths. In 2018 we found independents typically keep about half at 20 km.</div></div>'
       f'<div class="card pc"><div class="h3">Why it matters</div><div class="pp"><b>{pr[0][2]:.1f}</b><span>{pr[0][0]} ({"Liberal" if pr[0][1] == "LIB" else pr[0][1]})</span></div>'
       f'<div class="pp"><b>{pr[1][2]:.1f}</b><span>McKeeman (Independent)</span></div><div class="nt">Our projection after preferences: one of the closest seats in the state.</div></div></div>'
       '<div class="fine">Election-day polling places with 80+ formal votes, VEC count to 9:25 pm Monday. Projection includes the votes still to come. Estimates, not results.</div>')
CSS = (f'.vis{{margin:10px 0 6px}}.mp{{padding:8px 10px 8px}}.lg{{display:flex;gap:14px;justify-content:center;font-size:14px;color:{INK};margin-top:4px}}.lg i{{display:inline-block;width:12px;height:12px;border-radius:50%;margin-right:5px;vertical-align:-1px}}'
       f'.row2{{display:grid;grid-template-columns:1.7fr 1fr;gap:10px;margin-top:10px}}.dc,.pc{{padding:12px 16px}}.h3{{font-size:17px;font-weight:800;color:{NAVY};margin-bottom:6px}}'
       f'.dr{{display:grid;grid-template-columns:120px 1fr 48px;gap:8px;align-items:center;margin:6px 0}}.dr span{{font-size:15px;font-weight:700;color:{NAVY}}}.dr small{{display:block;font-size:12px;font-weight:500;color:{MUTED}}}'
       f'.dt{{height:18px;background:#F1EDE4;border-radius:4px}}.dt i{{display:block;height:100%;background:#7356A8;border-radius:4px}}.dr b{{font-size:18px;color:{NAVY};text-align:right}}'
       f'.nt{{font-size:14.5px;color:{INK};line-height:1.35;margin-top:6px}}.pp{{display:flex;align-items:baseline;gap:8px;margin:4px 0}}.pp b{{font-size:34px;color:{NAVY}}}.pp span{{font-size:15px;color:{MUTED}}}.fine{{margin-top:8px}}')
card('h74_hometown_2026', 'Home-town hero, 2026', 'How local is an independent’s vote?',
     f'Very. In Benambra, Lachie McKeeman took <b>{bv[0][1]:.0f}%</b> around Beechworth and Wooragee, and <b>{bv[3][1]:.0f}%</b> in the Upper Murray, over 50 km away.',
     vis, 'How does your booth compare?', foot_a='Find out at', h1=74, css=CSS)
cards.done()
print(best, bv, pr)
