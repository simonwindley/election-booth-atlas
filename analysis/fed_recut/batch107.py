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
def smap(cid, p, W=300, H=340):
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
SEATS = [('vic-williamstown', 'COAL', 'Williamstown', 'Paul Lindemann', 'Liberal', COL['LIB'], 'lowest in the state'),
         ('vic-preston', 'ONP', 'Preston', 'Franco Guardiani', 'One Nation', COL['ONP'], '5th lowest of 88'),
         ('vic-bendigo-west', 'FFP', 'Bendigo West', 'Christos Harisopoulos', 'Family First', '#8E5BB5', 'about normal')]
cols = ''
for cid, p, seat, who, party, col, note in SEATS:
    a = A[cid]; svg, n = smap(cid, p)
    cols += (f'<div class="sc"><div class="sh"><b>{seat}</b><small>{who} · {party}</small></div>{svg}'
             f'<div class="kp"><b>{a["kept"]:.0f}%</b><span>kept</span></div>'
             f'<div class="nm">{a["la"]:.1f}% for him v {a["lc"]:.1f}% for {party} in the upper house, same booths</div><div class="rk">{note}</div></div>')
vis = (f'<div class="row3">{cols}</div>'
       '<div class="key"><span><i style="background:#C0392B"></i>behind the party’s upper-house vote at that booth</span><span><i style="background:#2A62C9"></i>ahead</span><span><i style="background:#9A9384"></i>within a point</span></div>'
       '<div class="fine">All three were dropped after nominations closed, so the ballot and the VEC still list their party. Election-day polling places, count to Monday night. '
       '“Kept”: the candidate’s share against their party’s upper-house share at the same places, compared with the same gap in every other seat where the party stood. '
       'Williamstown also had two new local contenders (West Party, Briffa). Earlier dropped candidates (2016 to 2019) kept a median 86% on a previous-election yardstick; on that one, Williamstown and Bendigo West are both 72%.</div>')
CSS = (f'.vis{{margin:12px 0 10px}}.row3{{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}}.sc{{background:#fff;border:1px solid {LINE};border-radius:16px;padding:12px 12px 10px}}'
       f'.sh b{{display:block;font-size:24px;font-weight:800;color:{NAVY};line-height:1.1}}.sh small{{font-size:14px;color:{MUTED}}}.sc svg{{display:block;margin:6px 0 2px}}'
       f'.kp{{display:flex;align-items:baseline;gap:6px}}.kp b{{font-size:40px;font-weight:800;color:{NAVY};line-height:1}}.kp span{{font-size:16px;color:{MUTED}}}'
       f'.nm{{font-size:14.5px;color:{INK};line-height:1.3;margin-top:4px}}.rk{{font-size:14px;font-weight:700;color:{MUTED};margin-top:4px}}'
       f'.key{{display:flex;gap:18px;flex-wrap:wrap;margin:12px 4px 0;font-size:14.5px;color:{MUTED}}}.key i{{display:inline-block;width:12px;height:12px;border-radius:50%;margin-right:6px;vertical-align:-1px}}.fine{{margin-top:10px}}')
card('h69_dropped_2026', 'Dropped, but still on the ballot', 'Three candidates were dropped after the papers were printed. How did they go?',
     'All three kept most of the vote. Williamstown’s Liberal ran furthest behind his party’s upper-house vote of any seat in Victoria.',
     vis, 'Who’s on your ballot paper?', 'See it at', h1=62, css=CSS)
cards.done()
