"""Batch 111: h73 early votes lean further (closes the loop on e06_early_lean, 27 Nov). Past years from the e06 alt (VEC results, seats where the
final two were Labor v Liberal/National, pooled). 2026: VEC two-candidate counts so far in the 47 seats where the VEC's pair is Labor v Coalition
(feed 12:42 UTC 30 Nov, VEC count to 9:25 pm Monday), pooled; within-seat check: median early gap -4.8 (38 seats), early more Coalition in 35 of 38."""
import json, collections
import cards
from cards import card, NAVY, INK, MUTED, LINE, COL
L = json.load(open('/tmp/claude-0/sp/eba/site/data/live/latest.json'))['contests']
g = lambda p: 'COAL' if p in ('LIB', 'NAT') else p
agg = collections.defaultdict(collections.Counter); seats = 0
for cid, c in L.items():
    P = {x['candidate_id']: g(x['party']) for x in c['candidates']}
    if sorted(P.get(x) for x in (c.get('tcp_pair') or [])) != ['ALP', 'COAL']: continue
    seats += 1
    for b in c['booths'].values():
        ty = {'ordinary': 'day', 'early': 'early', 'postal': 'postal'}.get(b['type'])
        if ty and b.get('tcp'):
            for k, v in b['tcp'].items(): agg[ty][P[k]] += v
alp = {k: 100 * v['ALP'] / sum(v.values()) for k, v in agg.items()}
assert seats == 47 and round(alp['day'], 1) == 43.7 and round(alp['early'], 1) == 38.7 and round(alp['postal'], 1) == 33.0, (seats, alp)
YRS = [('2006', 55.4, 51.0, 47.3), ('2010', 48.3, 45.4, 43.6), ('2014', 52.2, 50.0, 44.7), ('2018', 58.1, 54.3, 49.7), ('2022', 55.0, 53.8, 51.9), ('2026', alp['day'], alp['early'], alp['postal'])]
SH = {'2006': 9, '2010': 16, '2014': 26, '2018': 37, '2022': 50}
mx = 12
cols = ''
for y, d, e, p in YRS:
    ge, gp = d - e, d - p
    cols += (f'<div class="yc{" now" if y == "2026" else ""}"><div class="bars"><div class="b"><em>{ge:.1f}</em><i class="e" style="height:{100 * ge / mx:.0f}%"></i></div>'
             f'<div class="b"><em>{gp:.1f}</em><i class="p" style="height:{100 * gp / mx:.0f}%"></i></div></div><span>{y}{"*" if y == "2026" else ""}</span>'
             f'<small>{"56% early so far" if y == "2026" else str(SH[y]) + "% early"}</small></div>')
vis = (f'<div class="card ch"><div class="h3">How much more Coalition than election-day votes<span>points, Labor v Coalition seats, after preferences</span></div>'
       f'<div class="ycs">{cols}</div><div class="ky"><span><i class="e"></i>Early votes</span><span><i class="p"></i>Postal votes</span></div></div>'
       f'<div class="row3"><div class="bx"><span>Election day, 2026</span><b>{alp["day"]:.1f}</b><em>Labor’s share after preferences</em></div>'
       f'<div class="bx"><span>Early votes</span><b>{alp["early"]:.1f}</b><em>more Coalition in 35 of 38 seats</em></div>'
       f'<div class="bx"><span>Postal votes</span><b>{alp["postal"]:.1f}</b><em>with more still arriving</em></div></div>'
       f'<div class="fine">* 2026: the VEC’s two-candidate counts so far in the {seats} seats where its pair is Labor v Liberal or National (count to 9:25 pm Monday); early and postal votes are still being counted. '
       'Earlier years: final VEC counts in seats where the final two were Labor and the Coalition. Bars: Labor’s election-day share minus its early (or postal) share.</div>')
CSS = (f'.vis{{margin:14px 0 8px}}.ch{{padding:14px 20px 12px}}.h3{{font-size:18px;font-weight:800;color:{NAVY}}}.h3 span{{font-weight:500;color:{MUTED};font-size:14px;margin-left:8px}}'
       f'.ycs{{display:grid;grid-template-columns:repeat(6,1fr);gap:10px;height:330px;margin-top:10px}}.yc{{display:flex;flex-direction:column;align-items:center}}.bars{{flex:1;display:flex;gap:6px;align-items:flex-end;width:100%}}'
       f'.b{{flex:1;height:100%;display:flex;flex-direction:column;justify-content:flex-end;align-items:center}}.b em{{font-style:normal;font-size:15px;font-weight:700;color:{NAVY};margin-bottom:3px}}'
       f'.b i{{display:block;width:100%;border-radius:5px 5px 0 0}}i.e{{background:#7FA3C9}}i.p{{background:#2F5D8C}}.yc span{{font-size:17px;font-weight:800;color:{NAVY};margin-top:6px}}.yc small{{font-size:13px;color:{MUTED}}}'
       f'.yc.now span{{color:#C0392B}}.yc.now .b em{{color:#C0392B;font-size:17px}}'
       f'.ky{{display:flex;gap:18px;font-size:14.5px;color:{INK};margin-top:8px}}.ky i{{display:inline-block;width:14px;height:12px;border-radius:3px;margin-right:6px}}'
       f'.row3{{display:grid;grid-template-columns:repeat(3,1fr);gap:10px;margin-top:10px}}.bx{{background:#fff;border:1px solid {LINE};border-radius:14px;padding:10px 14px}}'
       f'.bx span{{display:block;font-size:14px;font-weight:700;color:{MUTED}}}.bx b{{font-size:38px;font-weight:800;color:{NAVY};line-height:1.1}}.bx em{{display:block;font-style:normal;font-size:14px;color:{MUTED}}}.fine{{margin-top:8px}}')
ge, gp = alp['day'] - alp['early'], alp['day'] - alp['postal']
card('h73_early_lean', 'Early votes lean further', 'Did early votes vote differently this time?',
     f'More than ever. On the count so far, early votes ran <b>{ge:.0f} points</b> more Coalition than election-day votes, and postals <b>{gp:.0f}</b>: the widest gaps in 20 years.',
     vis, 'How did your booth vote?', foot_a='Find out at', h1=80, css=CSS)
cards.done()
print('gaps', round(ge, 1), round(gp, 1))
