"""Batch 82: h43 Labor's fall, mapped. Three maps on one colour scale (points of first preference): Labor's fall, the Greens + Socialists rise,
One Nation's rise. 2026 count so far v 2022 final, same boundaries. Narracan left blank (2022 vote deferred; no Labor candidate at the 2023 supplementary).
Replaces the h42 draft, which wrongly compared Narracan's 2026 count against an empty 2022 base."""
import json, csv, collections, datetime as dt, math
import cards
from cards import card, NAVY, INK, MUTED, LINE, COL, _feats, _path
E = '/tmp/claude-0/sp/eba/'
L = json.load(open(E + 'site/data/live/latest.json'))
TS = (dt.datetime.fromisoformat(L['fetched_at']) + dt.timedelta(hours=11)).strftime('%-I:%M %p %A').replace('AM', 'am').replace('PM', 'pm')
G = lambda p: 'COAL' if p in ('LIB', 'NAT') else p
K = {r['candidate_id']: (r['contest_id'], G(r['party'])) for r in csv.DictReader(open(E + 'data/vic2022/candidates.csv'))}
a = collections.defaultdict(collections.Counter)
for r in csv.DictReader(open(E + 'data/vic2022/fp_votes.csv')):
    if r['candidate_id'] in K: a[K[r['candidate_id']][0]][K[r['candidate_id']][1]] += int(r['votes'] or 0)
b = collections.defaultdict(collections.Counter)
for cid, c in L['contests'].items():
    for k in c['candidates']: b[cid][G(k['party'])] += k['fp_votes'] or 0
sh = lambda C: {p: 100 * n / sum(C.values()) for p, n in C.items()}
OK = [d for d in b if sum(a.get(d, {}).values()) > 0]; SKIP = [L['contests'][d]['name'] for d in b if d not in OK]
ta, tb = collections.Counter(), collections.Counter()
for d in OK: ta.update(a[d]); tb.update(b[d])
A, B = sh(ta), sh(tb)
st = {'ALP': B['ALP'] - A['ALP'], 'GS': B['GRN'] + B['VSP'] - A['GRN'] - A['VSP'], 'ONP': B['ONP'] - A['ONP']}
seat = {}
for d in OK:
    x, y = sh(a[d]), sh(b[d])
    seat[d] = dict(name=L['contests'][d]['name'], ALP=y.get('ALP', 0) - x.get('ALP', 0), GS=y.get('GRN', 0) + y.get('VSP', 0) - x.get('GRN', 0) - x.get('VSP', 0), ONP=y.get('ONP', 0) - x.get('ONP', 0))
n = len(OK)
alp_fell = sum(s['ALP'] < 0 for s in seat.values()); on_more = sum(s['ONP'] > s['GS'] for s in seat.values())
gs_more = sorted([s for s in seat.values() if s['GS'] > s['ONP']], key=lambda s: -s['GS'])
print('skip', SKIP, 'n', n, 'Labor fell in', alp_fell, '| ONP > G+S in', on_more, '| G+S > ONP:', [(s['name'], round(s['GS'], 1), round(s['ONP'], 1), round(s['ALP'], 1)) for s in gs_more])
print({k: round(v, 1) for k, v in st.items()}, 'ALP+GRN+VSP', round(A['ALP'] + A['GRN'] + A['VSP'], 1), round(B['ALP'] + B['GRN'] + B['VSP'], 1))
print('ONP top', [(s['name'], round(s['ONP'], 1)) for s in sorted(seat.values(), key=lambda s: -s['ONP'])[:12]])
print('ALP top', [(s['name'], round(s['ALP'], 1)) for s in sorted(seat.values(), key=lambda s: s['ALP'])[:12]])
# one scale, five steps, each party in its own hue
BINS = [5, 10, 15, 20]; LAB = ['under 5', '5–10', '10–15', '15–20', '20+']
RAMP = {'ALP': ['#FBE3DF', '#F4B3AA', '#EB7F72', '#D9443A', '#9E2820'], 'GS': ['#DDF1E2', '#A9DBB6', '#6CC085', '#2E9E4F', '#1B6631'],
        'ONP': ['#FCE6D1', '#F8C08C', '#F29A4C', '#E0700C', '#9E4E08']}
FELL = '#D9D4CA'; BLANK = '#F4F1EA'
def colour(k, v):
    m = -v if k == 'ALP' else v
    if m < 0: return FELL
    return RAMP[k][sum(m >= t for t in BINS)]
fills = {k: {d: colour(k, s[k]) for d, s in seat.items()} for k in RAMP}
KX = math.cos(math.radians(36.6))
def metro(fill, w, box=(144.60, 145.40, -38.11, -37.59), lab=None):
    x0, x1, y0, y1 = box; sc = w / ((x1 - x0) * KX); h = (y1 - y0) * sc
    gx = lambda lon: (lon - x0) * KX * sc; gy = lambda lat: (y1 - lat) * sc
    near = lambda f: any(x0 - .4 < p[0] < x1 + .4 and y0 - .4 < p[1] < y1 + .4 for poly in (f['geometry']['coordinates'] if f['geometry']['type'] == 'MultiPolygon' else [f['geometry']['coordinates']]) for p in poly[0][::25])
    paths = ''.join(f'<path d="{_path(f["geometry"], gx, gy)}" fill="{fill.get(f["properties"]["contest_id"], BLANK)}"/>' for f in _feats() if near(f))
    t = ''
    if lab:
        lx, ly = gx(lab[0]), gy(lab[1])
        t = f'<text x="{lx:.1f}" y="{ly:.1f}" font-size="15" font-weight="800" fill="{NAVY}" stroke="#fff" stroke-width="4" paint-order="stroke" text-anchor="middle">{lab[2]}</text>'
    cid = 'm' + str(len(fill)) + str(abs(hash(str(sorted(fill.items())[:3]))) % 9999)
    return (f'<svg viewBox="0 0 {w} {h:.0f}" width="{w}" height="{h:.0f}" style="display:block"><clipPath id="{cid}"><rect width="{w}" height="{h:.0f}" rx="10"/></clipPath>'
            f'<rect width="{w}" height="{h:.0f}" rx="10" fill="#EAF2F8"/><g clip-path="url(#{cid})" stroke="#fff" stroke-width=".9" stroke-linejoin="round">{paths}</g>{t}</svg>'), h
def state(fill, w, box=(144.60, 145.40, -38.12, -37.58)):
    lon0, lat0, lon1, lat1 = 140.962, -33.981, 149.976, -39.136; sc = w / ((lon1 - lon0) * KX); h = (lat0 - lat1) * sc
    fx = lambda lon: (lon - lon0) * KX * sc; fy = lambda lat: (lat0 - lat) * sc
    p = ''.join(f'<path d="{_path(f["geometry"], fx, fy)}" fill="{fill.get(f["properties"]["contest_id"], BLANK)}"/>' for f in _feats())
    x0, x1, y0, y1 = box
    return (f'<svg viewBox="0 0 {w} {h:.0f}" width="{w}" height="{h:.0f}" style="display:block"><g stroke="#fff" stroke-width=".5" stroke-linejoin="round">{p}</g>'
            f'<rect x="{fx(x0):.1f}" y="{fy(y1):.1f}" width="{fx(x1) - fx(x0):.1f}" height="{fy(y0) - fy(y1):.1f}" fill="none" stroke="{NAVY}" stroke-width="1.6"/></svg>')
W = 300
COLS = [('ALP', 'Labor', 'fell', None), ('GS', 'Greens + Socialists', 'rose', (144.985, -37.705, 'inner north')), ('ONP', 'One Nation', 'rose', None)]
cols = ''
for k, nm, verb, lab in COLS:
    m, mh = metro(fills[k], W, lab=lab)
    v = st[k]
    sg = '−' if k == 'ALP' else '+'
    nb = 6 if k == 'GS' else 5
    sws = ''.join(f'<i style="background:{c}"></i>' for c in RAMP[k]) + (f'<i class="fl" style="background:{FELL}"></i>' if k == 'GS' else '')
    tk = ''.join(f'<em style="left:{100 * q / nb:.2f}%">{"0" if q == 0 else sg + str(5 * q)}</em>' for q in range(5)) + (f'<em class="fe" style="left:{100 * 5.5 / nb:.2f}%">fell</em>' if k == 'GS' else '')
    lg = f'<div class="lg">{sws}</div><div class="tk">{tk}</div>'
    cols += (f'<div class="mc"><div class="hd" style="border-color:{RAMP[k][3]}"><b>{nm}</b><span>{verb} {abs(v):.1f} points statewide</span></div>'
             f'{m}<div class="sl">Melbourne</div>{state(fills[k], W)}<div class="sl">Victoria</div><div class="lt">Darker = bigger {"fall" if k == "ALP" else "rise"} (points)</div>{lg}</div>')
IN = ['Northcote', 'Brunswick', 'Preston', 'Pascoe Vale']; ia, ib = collections.Counter(), collections.Counter()
for d in OK:
    if seat[d]['name'] in IN: ia.update(a[d]); ib.update(b[d])
IA, IB = collections.defaultdict(float, sh(ia)), collections.defaultdict(float, sh(ib)); inn = {'ALP': IB['ALP'] - IA['ALP'], 'GS': IB['GRN'] + IB['VSP'] - IA['GRN'] - IA['VSP'], 'ONP': IB['ONP'] - IA['ONP']}
print('inner north', {k: round(v, 1) for k, v in inn.items()})
key = (f'<div class="inn"><b>Inner north</b><span>Northcote, Brunswick, Preston and Pascoe Vale together</span>'
       f'<div class="iv"><em style="color:{RAMP["ALP"][3]}">Labor −{abs(inn["ALP"]):.1f}</em><em style="color:{RAMP["GS"][4]}">Greens + Socialists {inn["GS"]:+.1f}</em><em style="color:{RAMP["ONP"][4]}">One Nation {inn["ONP"]:+.1f}</em></div></div>')
vis = (f'<div class="row3">{cols}</div>{key}'
       f'<div class="fine">VEC first preferences to {TS} Melbourne time, counted so far, v 2022 on the same boundaries. Each map uses the same steps, so the shades compare: a Labor fall of 15 looks as dark as a One Nation rise of 15. '
       f'Narracan is blank (2022 vote deferred; no Labor candidate at the 2023 supplementary). Net shifts in each party\'s share, not where individual voters went.</div>')
CSS = (f'.vis{{margin:14px 0 10px;justify-content:flex-start}}.row3{{display:flex;gap:26px}}.mc{{width:{W}px}}'
       f'.hd{{border-top:6px solid;padding-top:8px;margin-bottom:10px}}.hd b{{display:block;font-size:24px;font-weight:800;color:{NAVY}}}.hd span{{font-size:18px;color:{INK};font-weight:600}}'
       f'.sl{{font-size:13.5px;color:{MUTED};font-weight:600;margin:4px 0 10px}}'
       f'.lg{{display:flex;gap:0;margin-top:2px}}.lg i{{flex:1;height:16px}}.lg i:first-child{{border-radius:3px 0 0 3px}}.lg i:nth-child(5){{border-radius:0 3px 3px 0}}.lg i.fl{{margin-left:6px;border-radius:3px}}.tk{{position:relative;height:18px;margin-top:3px}}.tk em{{position:absolute;transform:translateX(-50%);font-style:normal;font-size:13px;font-weight:600;color:{INK}}}.tk em:first-child{{transform:none}}'
       f'.lt{{font-size:14px;font-weight:700;color:{NAVY};margin-bottom:5px}}.ky{{font-size:15px;color:{MUTED};margin-top:12px}}'
       f'.inn{{background:#fff;border:1px solid {LINE};border-radius:14px;padding:12px 18px;margin-top:14px}}.inn b{{font-size:20px;color:{NAVY};font-weight:800}}.inn span{{font-size:15px;color:{MUTED};margin-left:10px}}'
       f'.iv{{display:flex;gap:30px;margin-top:6px}}.iv em{{font-style:normal;font-size:21px;font-weight:800}}')
card('h43_labor_fall_mapped', 'Labor\'s fall, mapped', 'Labor fell in every seat we can compare. Who rose?',
     f'In the inner north, the Greens and Socialists rose by close to what Labor lost. Across most of the state, One Nation rose instead.',
     vis, 'Every booth, every seat.', foot_a='Live at', h1=80, css=CSS)
cards.done()
json.dump(dict(st=st, n=n, alp_fell=alp_fell, on_more=on_more, gs_more=[s['name'] for s in gs_more], feed=L['fetched_at']), open('h43_stats.json', 'w'))

print('G+S 10+ seats', [(s['name'], round(s['GS'], 1)) for s in seat.values() if s['GS'] >= 10])
print('GRN, VSP statewide', round(B['GRN'] - A['GRN'], 1), round(B['VSP'] - A['VSP'], 1))
alt = (f'Election Booth Atlas card titled "Labor\'s fall, mapped": Labor fell in every seat we can compare; who rose? In the inner north, the Greens and Socialists rose by close to what Labor lost. Across most of the state, One Nation rose instead. '
       f'Three sets of maps, Melbourne and all of Victoria, on one colour scale of change in first preferences since 2022. '
       f'Labor fell {abs(st["ALP"]):.1f} points statewide; its map is red everywhere, mostly by 15 points or more; the biggest falls, over 25 points, were in Kalkallo, Bendigo East, Carrum, South Barwon, Bendigo West, Mill Park and Geelong. '
       f'The Greens and Socialists together rose {st["GS"]:.1f} points statewide; their map is pale almost everywhere, rising 10 points or more only in Northcote, Preston, Pascoe Vale and Brunswick in the inner north, plus Bayswater and Bendigo West. '
       f'One Nation rose {st["ONP"]:.1f} points statewide; its map is dark orange across regional Victoria and the outer suburbs, and lighter in inner Melbourne. '
       f'Inner north (Northcote, Brunswick, Preston and Pascoe Vale together): Labor −{abs(inn["ALP"]):.1f}, Greens and Socialists +{inn["GS"]:.1f}, One Nation +{inn["ONP"]:.1f}. '
       f'VEC count to {TS} Melbourne time v 2022 on the same boundaries. Narracan is left blank: its 2022 vote was deferred and Labor did not stand at the 2023 supplementary. '
       f'These are net shifts in each party\'s share, not where individual voters went.')
alt_x = (f'Three maps of Victoria, one colour scale, change in first preferences since 2022. Labor fell {abs(st["ALP"]):.1f} points statewide, in every comparable seat. '
         f'Greens and Socialists rose {st["GS"]:.1f}, most in the inner north (Northcote, Brunswick, Preston, Pascoe Vale: Labor −{abs(inn["ALP"]):.1f}, Greens and Socialists +{inn["GS"]:.1f}, One Nation +{inn["ONP"]:.1f}). '
         f'One Nation rose {st["ONP"]:.1f}, most across the regions and outer suburbs. Net shifts, not individual voters.')
json.dump(dict(alt=alt, alt_x=alt_x, feed=L['fetched_at'], st=st, inner=inn, n=n), open('h43.json', 'w')); print(len(alt), len(alt_x))
