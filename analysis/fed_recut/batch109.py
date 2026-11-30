"""Batch 109: h71 where the Greens grow next. Statewide Greens first-preference share by seat (counted so far, feed 12:42 UTC 30 Nov), Melbourne inset;
projected Greens wins and close second places from rows_live_1242.json (Atlas projection incl. votes still to come)."""
import json, gzip
import cards
from cards import card, legend, vicmap, NAVY, INK, MUTED, LINE, COL
L = json.load(open('/tmp/claude-0/sp/eba/site/data/live/latest.json'))['contests']
R = {x['cid']: x for x in json.load(open('/tmp/claude-0/sp/rows_live_1242.json')) if x.get('pair')}
def gsh(c):
    t = sum(x['fp_votes'] or 0 for x in L[c]['candidates']); return 100 * sum(x['fp_votes'] or 0 for x in L[c]['candidates'] if x['party'] == 'GRN') / t if t else 0
BINS = [(8, '#E3F1E6', 'under 8'), (12, '#BFE2C9', '8–12'), (16, '#8FCDA2', '12–16'), (20, '#58B176', '16–20'), (30, '#2E9150', '20–30'), (101, '#16642F', '30+')]
col = lambda v: next(c for t, c, l in BINS if v < t)
fill = {c: col(gsh(c)) for c in L}
won = sorted(((L[c]['name'], R[c]['pair'][0][2]) for c in R if R[c]['pair'][0][1] == 'GRN'), key=lambda t: -t[1])
close = sorted(((L[c]['name'], R[c]['pair'][1][2]) for c in R if R[c]['pair'][1][1] == 'GRN' and R[c]['pair'][1][2] >= 48), key=lambda t: -t[1])
second = sum(1 for c in R if R[c]['pair'][1][1] == 'GRN')
assert len(won) == 8 and second == 21 and [n for n, s in close] == ['Essendon', 'Albert Park', 'Ivanhoe', 'Monbulk', 'Prahran'], (won, close, second)
svg = vicmap(fill, W=560, inset_w=220, shift=0)
strip = (f'<div class="gs"><div class="gr"><span>Projected Greens wins</span><b>8</b><em>(4 in 2022)</em><p>' + ', '.join(n for n, s in won) + '</p></div>'
         f'<div class="gr"><span>Within 2 points of winning</span><b>5</b><p>' + ', '.join(f'{n} {s:.1f}' for n, s in close) + '</p></div>'
         f'<div class="gr"><span>Projected second</span><b>{second}</b><p>seats where the Greens are now the main challenger</p></div></div>')
PN = {'LIB': 'Lib', 'NAT': 'Nat', 'ALP': 'Lab', 'VSP': 'Soc', 'IND': 'Ind', 'ONP': 'ON'}
rows2 = []
for c in R:
    pr = R[c]['pair']; gi = [i for i, x in enumerate(pr) if x[1] == 'GRN']
    if not gi: continue
    gsh2 = pr[gi[0]][2]; opp = pr[1 - gi[0]]
    if gsh2 >= 48: rows2.append((L[c]['name'], gsh2, opp[1]))
rows2.sort(key=lambda t: -t[1]); assert len(rows2) == 13, rows2
bars = ''.join(f'<div class="br"><span>{n}</span><div class="bt"><i style="width:{g:.1f}%;background:{COL["GRN"]}"></i><i style="flex:1;background:#D9D2C4"></i><u></u></div>'
               f'<b>{g:.1f}</b><em>v {PN.get(o, o)}</em></div>' for n, g, o in rows2)
vis = (f'<div class="top2"><div class="card mp">{svg}{legend([(l, c) for t, c, l in BINS])}<div class="lt">Greens first preferences, % counted so far</div></div>'
       f'<div class="card tp"><div class="tt">Greens after preferences<span>projected, %</span></div>{bars}</div></div>{strip}'
       '<div class="fine">VEC first preferences counted so far (count to Monday night). Projected wins, second places and shares after preferences are the Atlas model’s, '
       'including the votes still to come. Estimates, not results.</div>')
CSS = (f'.top2{{display:grid;grid-template-columns:1.05fr 1fr;gap:10px}}.tp{{padding:10px 14px}}.tt{{font-size:17px;font-weight:800;color:{NAVY};margin-bottom:4px}}.tt span{{font-weight:500;color:{MUTED};font-size:13px;margin-left:6px}}'
       f'.br{{display:grid;grid-template-columns:100px 1fr 40px 42px;gap:6px;align-items:center;margin:11px 0;font-size:15px}}.br span{{font-weight:700;color:{NAVY};white-space:nowrap;overflow:hidden}}.br b{{text-align:right;color:{COL["GRN"]};font-variant-numeric:tabular-nums}}.br em{{font-style:normal;color:{MUTED};font-size:12.5px}}'
       f'.bt{{display:flex;height:16px;border-radius:3px;overflow:hidden;position:relative}}.bt u{{position:absolute;left:50%;top:-3px;bottom:-3px;border-left:2px dashed {NAVY}}}'
       f'.vis{{margin:8px 0 6px}}.mp{{padding:10px 14px 12px}}.mlg{{font-size:12.5px;gap:6px;margin-top:4px;flex-wrap:wrap}}.mlg i{{width:14px;height:11px;margin-right:3px}}.lt{{text-align:center;font-size:14px;color:{MUTED};margin-top:4px}}'
       f'.gs{{display:grid;grid-template-columns:1.3fr 1.3fr 1fr;gap:10px;margin-top:10px}}.gr{{background:#fff;border:1px solid {LINE};border-radius:14px;padding:10px 14px}}'
       f'.gr span{{display:block;font-size:14px;font-weight:700;color:{MUTED}}}.gr b{{font-size:40px;font-weight:800;color:{COL["GRN"]};line-height:1.05}}.gr em{{font-style:normal;color:{MUTED};font-size:15px;margin-left:6px}}'
       f'.gr p{{margin:2px 0 0;font-size:14.5px;color:{INK};line-height:1.3}}.fine{{margin-top:8px}}')
card('h71_greens_grow', 'Where the Greens grow', 'How far did the green spread?',
     'Our projection: the Greens double to 8 seats, and come within 2 points in five more.',
     vis, 'Every booth, every count.', foot_a='Live at', h1=74, css=CSS)
cards.done()
