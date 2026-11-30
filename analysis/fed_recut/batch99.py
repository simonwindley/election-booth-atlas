"""Batch 99: h62 Albert Park. Count to 5:35 pm Monday 30 Nov (latest_0635.json); projection mel_0635.json (Cook 50.9).
Map: election-day booths in the VEC's Greens v Liberal count in full, filled by who leads there; not yet = grey."""
import json, gzip, math
import cards
from cards import card, seatmap, NAVY, INK, MUTED, LINE, COL
C2 = dict(COL); NM = {'LIB': 'Liberal', 'ALP': 'Labor', 'GRN': 'Greens', 'ONP': 'One Nation'}
cid = 'vic-albert-park'
D = json.load(open('/tmp/claude-0/sp/latest_0635.json'))['contests']; c = D[cid]
M = json.load(open('/tmp/claude-0/sp/mel_0635.json'))[cid]
P = {k['candidate_id']: k['party'] for k in c['candidates']}
A, B = c['tcp_pair']  # Semmens (GRN), Cook (LIB)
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
cnt, rest = {}, {}; tot = {A: 0, B: 0}; dots = []; nfull = 0; ncnt = 0
for bid, b in c['booths'].items():
    f = b.get('fp') or {}; T = sum(f.values()); t = b.get('tcp') or {}
    if not T: continue
    if A in t: tot[A] += t[A]; tot[B] += t[B]
    full = A in t and abs(t[A] + t[B] - T) < 0.03 * T
    addfp(cnt if full else rest, f)
    if full: ncnt += T
    if full and b['type'] == 'ordinary': nfull += 1
    if b['type'] == 'ordinary' and bid in geo:
        col = (C2['GRN'] if t[A] >= t[B] else C2['LIB']) if full else '#D3CCBE'
        dots.append((geo[bid][0], geo[bid][1], col, 5 + math.sqrt(T) / 2.4, b['name'], full, round(100 * t[A] / (t[A] + t[B])) if full else None))
norm = lambda d: {k: 100 * v / sum(d.values()) for k, v in d.items()}
cnt, rest = norm(cnt), norm(rest); tv = tot[A] + tot[B]; ks = 100 * tot[A] / tv
dots.sort(key=lambda d: -d[3])
LBL = {'St Kilda South': (-18, 8), 'St Kilda Beach': (-18, 8), 'South Melbourne': (20, -16), 'Port Melbourne West': (10, 44)}
labels = [(lo, la, f'{n} {s}%', *LBL[n]) for lo, la, _, _, n, full, s in dots if n in LBL and full]
print([(n, round(lo,4), round(la,4)) for lo, la, _, _, n, full, s in dots if full])
xs = [d[0] for d in dots]; ys = [d[1] for d in dots]; mx = (max(xs) - min(xs)) * .10; my = (max(ys) - min(ys)) * .10
mp = seatmap('vic_la_2022', cid, [d[:4] for d in dots], labels, W=560, H=500, pad=4, box=(min(xs) - mx, max(xs) + mx, min(ys) - my, max(ys) + my))
key = (f'<div class="mk"><span><i style="background:{C2["GRN"]}"></i>Counted, Semmens ahead</span><span><i style="background:{C2["LIB"]}"></i>Counted, Cook ahead</span>'
       f'<span><i style="background:#D3CCBE"></i>Not yet</span></div>')
tile = lambda big, col, lab, sub: f'<div class="st"><b style="color:{col}">{big}</b><span>{lab}</span><em>{sub}</em></div>'
rm = round(M['hybrid']['rest'], -2)
side = ('<div class="side"><h5>Semmens (Greens) v Cook (Liberal)</h5>'
        + tile(f'{ks:.0f}%', C2['GRN'], 'Semmens in the VEC’s count so far', f'{tv:,} votes, mostly the Greens’ best booths')
        + tile(f'{rm:,.0f}', NAVY, 'votes still to split', 'where the Liberal vote is higher')
        + tile(f'{M["proj"][0][2]:.1f}', C2['LIB'], f'{M["proj"][0][0]} on our projection', f'{M["proj"][1][0]} {M["proj"][1][2]:.1f}')
        + '</div>')
rows = ''
for p in ['LIB', 'GRN', 'ALP', 'ONP']:
    rows += f'<div class="cr"><span>{NM[p]}</span>'
    for g, lb, op in ((cnt, 'Counted', 1), (rest, 'The rest', .45)):
        v = g.get(p, 0); rows += f'<div class="bl"><em>{lb}</em><div class="t"><i style="width:{100 * v / 42:.1f}%;background:{C2[p]};opacity:{op}"></i></div><b>{v:.1f}%</b></div>'
    rows += '</div>'
vis = (f'<div class="wrap"><div class="mapc">{mp}{key}</div>{side}</div>'
       f'<div class="box"><h5>First preferences: the booths in the VEC’s count v the rest of the seat</h5><div class="cmp">{rows}</div>'
       f'<div class="nt">The new count covers {nfull} election-day booths and two early-voting centres in full ({ncnt:,} votes). The rest of the seat, including most postal and early votes, has a Liberal first-preference vote <b>{rest["LIB"] - cnt["LIB"]:.0f} points</b> higher.</div></div>'
       '<div class="fine">VEC count to 5:35 pm Monday. Map: election-day booths, sized by first-preference votes; percentages: Semmens’s two-candidate share. Projection: our model with the votes still to come, the registered how-to-vote cards and the VEC’s two-candidate counts so far. Estimates, not results.</div>')
CSS = (f'.vis{{margin:10px 0 2px;justify-content:flex-start}}.wrap{{display:flex;gap:16px;align-items:flex-start}}.mapc{{flex:0 0 450px}}.mapc svg{{width:450px!important;height:402px!important}}'
       f'.mk{{display:flex;gap:4px 12px;flex-wrap:wrap;font-size:14.5px;color:{INK};margin-top:7px}}.mk i{{display:inline-block;width:14px;height:14px;border-radius:50%;margin-right:5px;vertical-align:-2px;border:1px solid rgba(27,43,75,.35)}}'
       f'.side{{flex:1;min-width:0}}h5{{font-size:14px;font-weight:800;color:{MUTED};text-transform:uppercase;letter-spacing:.03em;margin:0 0 6px}}'
       f'.st{{background:#fff;border:1px solid {LINE};border-radius:14px;padding:8px 14px;margin-top:8px}}.st b{{display:block;font-size:40px;font-weight:800;line-height:1}}.st span{{display:block;font-size:18px;font-weight:700;color:{INK};margin-top:4px}}.st em{{display:block;font-style:normal;font-size:15px;color:{MUTED};margin-top:2px}}'
       f'.box{{background:#fff;border:1px solid {LINE};border-radius:16px;padding:12px 18px;margin-top:10px}}.cmp{{display:grid;grid-template-columns:1fr 1fr;gap:2px 22px}}'
       f'.cr{{margin-top:4px}}.cr>span{{display:block;font-size:17px;font-weight:800;color:{INK}}}.bl{{display:grid;grid-template-columns:80px 1fr 54px;gap:6px;align-items:center;margin:1px 0}}.bl em{{font-style:normal;font-size:13px;color:{MUTED}}}'
       f'.bl .t{{height:12px;background:#F1EDE4;border-radius:3px;position:relative}}.bl .t i{{position:absolute;left:0;top:0;bottom:0;border-radius:3px}}.bl b{{font-size:14px;text-align:right;color:{INK};font-variant-numeric:tabular-nums}}'
       f'.nt{{font-size:15.5px;color:{INK};line-height:1.35;margin-top:8px}}.nt b{{color:{NAVY}}}')
card('h62_albert_park', 'Albert Park', 'Why do the Greens lead the count but not our projection?',
     f'The VEC’s Greens v Liberal count so far is mostly from the Greens’ best booths. The rest of the seat leans Liberal, and our projection has <b>{M["proj"][0][0]} {M["proj"][0][2]:.1f}</b>.',
     vis, 'Every booth, every count.', foot_a='Live at', h1=76, css=CSS)
cards.done()
print(nfull, ncnt, tv, ks, rm, {k: round(v, 1) for k, v in cnt.items()}, {k: round(v, 1) for k, v in rest.items()})
print([(d[4], d[5], d[6]) for d in dots])
