"""Batch 98: h61 Melton v2 with a booth map and the postal votes (count to 5:35 pm Monday 30 Nov, latest_0635.json; projection mel_0635.json).
Map: election-day booths in the VEC's One Nation v Labor count in full, filled by who leads there; not yet = grey; sized by first-preference votes.
Tiles: Katselis on the realigned booths, on the postals counted so far (1,418 of 2,626), and the VEC's total."""
import json, gzip, math
import cards
from cards import card, seatmap, NAVY, INK, MUTED, LINE, COL
C2 = dict(COL)
NM = {'LIB': 'Liberal', 'ALP': 'Labor', 'GRN': 'Greens', 'ONP': 'One Nation'}
cid = 'vic-melton'
D = json.load(open('/tmp/claude-0/sp/latest_0635.json'))['contests']; c = D[cid]
M = json.load(open('/tmp/claude-0/sp/mel_0635.json'))[cid]
P = {k['candidate_id']: k['party'] for k in c['candidates']}; nm = {k['candidate_id']: k['surname'] for k in c['candidates']}
A, B = c['tcp_pair']  # A = Katselis (ONP), B = Borg (ALP)
G = json.load(gzip.open('/tmp/claude-0/sp/eba/site/data/booths.json.gz')); GC = G['cols']
B26 = json.load(open('/tmp/claude-0/sp/eba/site/data/booth_geo_2026.json'))['booths']
geo = {}
for r in G['rows']:
    d = dict(zip(GC, r))
    if d['contest_id'] == cid and d['lat']: geo.setdefault(d['booth_id'], [d['lon'], d['lat']])
for k, v in B26.items():
    if k.startswith(cid + '-') and k not in geo: geo[k] = [v[1], v[0]]
def addfp(tgt, f):
    for k, v in f.items(): tgt[P[k]] = tgt.get(P[k], 0) + v
full_fp, post_fp, seat_fp = {}, {}, {}; kk = nn = 0; tot = {A: 0, B: 0}; pst = None; dots = []; nfull = 0
for bid, b in c['booths'].items():
    f = b.get('fp') or {}; T = sum(f.values()); t = b.get('tcp') or {}
    if not T: continue
    addfp(seat_fp, f)
    if A in t: tot[A] += t[A]; tot[B] += t[B]
    full = A in t and abs(t[A] + t[B] - T) < 0.03 * T and T >= 50
    if full: addfp(full_fp, f); kk += t[A]; nn += t[A] + t[B]; nfull += 1
    if b['type'] == 'postal' and A in t: addfp(post_fp, f); pst = (t[A], t[B], T)
    if b['type'] == 'ordinary' and bid in geo:
        col = (C2['ONP'] if t[A] >= t[B] else C2['ALP']) if full else '#D3CCBE'
        dots.append((geo[bid][0], geo[bid][1], col, 5 + math.sqrt(T) / 2.6, b['name'], full, round(100 * t[A] / (t[A] + t[B])) if full else None,
                     round(100 * sum(v for k, v in f.items() if P[k] == 'ONP') / T)))
norm = lambda d: {k: 100 * v / sum(d.values()) for k, v in d.items()}
full_fp, post_fp, seat_fp = norm(full_fp), norm(post_fp), norm(seat_fp)
kfull = 100 * kk / nn; kpost = 100 * pst[0] / (pst[0] + pst[1]); tv = tot[A] + tot[B]; ktot = 100 * tot[A] / tv
dots.sort(key=lambda d: -d[3])
LBL = {'Arnolds Creek': (20, -8), 'Bulmans': (10, 38), 'Kurunjang': (12, -18), 'Melton': (24, 12), 'Coburn': (22, 8), 'Melton South': (-22, 10), 'Strathtulloh': (-14, 36), 'Thornhill Park': (-16, -22), 'Exford': (22, 8)}
OFF = ('Toolern', 'Eynesbury')
labels = [(lo, la, f'{n} {s}%' if full else n, *LBL[n]) for lo, la, _, _, n, full, s, onp in dots if n in LBL]
feats = json.load(gzip.open('/tmp/claude-0/sp/eba/site/data/boundary_vic_la_2022.geojson.gz'))['features']
me = next(f for f in feats if f['properties']['contest_id'] == cid)
pts = [(d[0], d[1]) for d in dots if d[4] not in OFF]
x0, x1, y0, y1 = min(p[0] for p in pts), max(p[0] for p in pts), min(p[1] for p in pts), max(p[1] for p in pts)
mx, my = (x1 - x0) * .12, (y1 - y0) * .10
mp = seatmap('vic_la_2022', cid, [d[:4] for d in dots], labels, W=560, H=500, pad=4, box=(x0 - mx, x1 + mx, y0 - my, y1 + my))
offd = {d[4]: d for d in dots if d[4] in OFF}
key = (f'<div class="mk"><span><i style="background:{C2["ONP"]}"></i>Counted, Katselis ahead</span><span><i style="background:{C2["ALP"]}"></i>Counted, Borg ahead</span>'
       f'<span><i style="background:#D3CCBE"></i>Not yet</span></div><div class="off">Off the map: Toolern to the north, Katselis {offd["Toolern"][6]}%; Eynesbury to the south, not yet counted.</div>')
tile = lambda big, lab, sub: f'<div class="st"><b>{big}</b><span>{lab}</span><em>{sub}</em></div>'
side = ('<div class="side"><h5>Katselis (One Nation) v Borg (Labor)</h5>'
        + tile(f'{kfull:.0f}%', f'on the {nfull} realigned booths', f'One Nation’s strongest: {full_fp["ONP"]:.0f}% first preferences')
        + tile(f'{kpost:.0f}%', f'on the postal votes counted so far', f'{pst[0] + pst[1]:,} of {pst[2]:,}; {post_fp["ONP"]:.0f}% first preferences')
        + tile(f'{ktot:.0f}%', 'the VEC’s count so far', f'{tv:,} votes')
        + '</div>')
rows = ''
for p in ['ONP', 'LIB', 'ALP', 'GRN']:
    rows += f'<div class="cr"><span>{NM[p]}</span>'
    for g, lb, op in ((full_fp, 'Realigned booths', 1), (post_fp, 'Postals counted', .7), (seat_fp, 'Whole seat', .4)):
        v = g.get(p, 0); rows += f'<div class="bl"><em>{lb}</em><div class="t"><i style="width:{100 * v / 36:.1f}%;background:{C2[p]};opacity:{op}"></i></div><b>{v:.1f}%</b></div>'
    rows += '</div>'
sc = {frozenset(x[0] for x in pr): pr for pr in M['scen']}; kb = sc[frozenset(['Katselis', 'Borg'])]
three = sorted(M['three'], key=lambda x: -x[1])
vis = (f'<div class="wrap"><div class="mapc">{mp}{key}</div>{side}</div>'
       f'<div class="box"><h5>First preferences</h5><div class="cmp">{rows}</div>'
       f'<div class="nt">The postals have more Liberal voters, whose preferences mostly go to One Nation. '
       f'If Katselis makes the final two, our projection is <b>Katselis {kb[0][2]:.1f}</b> v Borg {kb[1][2]:.1f}. But on our projection Katselis drops out with three left '
       f'(Bingham {three[0][1]:.1f}, Borg {three[1][1]:.1f}, Katselis {three[2][1]:.1f}) and the Liberal, Bingham, wins.</div></div>'
       '<div class="fine">VEC count to 5:35 pm Monday. Map: Melton’s election-day booths, sized by first-preference votes; percentages: Katselis’s two-candidate share. Projections: our model with the votes still to come, the registered how-to-vote cards and the VEC’s two-candidate counts so far. Estimates, not results.</div>')
CSS = (f'.vis{{margin:10px 0 2px;justify-content:flex-start}}.wrap{{display:flex;gap:16px;align-items:flex-start}}.mapc{{flex:0 0 450px}}.mapc svg{{width:450px!important;height:402px!important}}.off{{font-size:14px;color:{MUTED};margin-top:3px}}'
       f'.mk{{display:flex;gap:4px 12px;flex-wrap:wrap;font-size:14.5px;color:{INK};margin-top:7px}}.mk i{{display:inline-block;width:14px;height:14px;border-radius:50%;margin-right:5px;vertical-align:-2px;border:1px solid rgba(27,43,75,.35)}}'
       f'.side{{flex:1;min-width:0}}h5{{font-size:14px;font-weight:800;color:{MUTED};text-transform:uppercase;letter-spacing:.03em;margin:0 0 6px}}'
       f'.st{{background:#fff;border:1px solid {LINE};border-radius:14px;padding:8px 14px;margin-top:8px}}.st b{{display:block;font-size:40px;font-weight:800;color:{C2["ONP"]};line-height:1}}.st span{{display:block;font-size:18px;font-weight:700;color:{INK};margin-top:4px}}.st em{{display:block;font-style:normal;font-size:15px;color:{MUTED};margin-top:2px}}'
       f'.box{{background:#fff;border:1px solid {LINE};border-radius:16px;padding:12px 18px;margin-top:10px}}.cmp{{display:grid;grid-template-columns:1fr 1fr;gap:2px 22px}}'
       f'.cr{{margin-top:4px}}.cr>span{{display:block;font-size:17px;font-weight:800;color:{INK}}}.bl{{display:grid;grid-template-columns:118px 1fr 50px;gap:6px;align-items:center;margin:1px 0}}.bl em{{font-style:normal;font-size:13px;color:{MUTED}}}'
       f'.bl .t{{height:11px;background:#F1EDE4;border-radius:3px;position:relative}}.bl .t i{{position:absolute;left:0;top:0;bottom:0;border-radius:3px}}.bl b{{font-size:14px;text-align:right;color:{INK};font-variant-numeric:tabular-nums}}'
       f'.nt{{font-size:15.5px;color:{INK};line-height:1.35;margin-top:8px}}.nt b{{color:{NAVY}}}')
card('h61_melton', 'Melton’s flows', 'Are One Nation’s preferences too weak to win Melton?',
     f'Katselis gets <b>{kfull:.0f}%</b> on the realigned booths but <b>{kpost:.0f}%</b> on the postals so far. The bigger risk: missing the final two.',
     vis, 'Every booth, every count.', foot_a='Live at', h1=76, css=CSS)
cards.done()
print(nfull, kfull, pst, kpost, tv, ktot, kb, three)
print({k: round(v, 1) for k, v in full_fp.items()}, {k: round(v, 1) for k, v in post_fp.items()}, {k: round(v, 1) for k, v in seat_fp.items()})
print([(d[4], d[5], d[6], d[7]) for d in dots])
