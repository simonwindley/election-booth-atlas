"""Batch 86: h47 Williamstown three-way. Atlas model (index.html modelledTcp, vic2026) on the VEC count to 8:30 pm Sunday; stages of the modelled count."""
import json
import cards
from cards import card, NAVY, INK, MUTED, LINE, COL
L = json.load(open('/tmp/claude-0/sp/eba/site/data/live/latest.json')); c = L['contests']['vic-williamstown']
tot = sum(k['fp_votes'] for k in c['candidates']); pct = round(100 * tot / c['enrolment'])
# stages from the model run (patch/t_will.mjs)
ST = [('First preferences', {'LIB': 8053, 'ALP': 7806, 'GRN': 6200, 'ONP': 5824}),
      ('After the Socialists', {'LIB': 8350, 'ALP': 8198, 'GRN': 7615, 'ONP': 5993}),
      ('After the Socialists, West Party and Briffa', {'ALP': 10213, 'LIB': 10021, 'GRN': 10016, 'ONP': 6690}),
      ('After One Nation', {'LIB': 14577, 'ALP': 11192, 'GRN': 11173})]
C2 = dict(COL); NM = {'LIB': 'Liberal', 'ALP': 'Labor', 'GRN': 'Greens', 'ONP': 'One Nation'}
mx = 15500
def stage(t, d, hl=None):
    rows = ''.join(f'<div class="r"><span>{NM[p]}</span><div class="t"><i style="width:{100 * v / mx:.1f}%;background:{C2[p]}"></i></div><b>{v:,}</b></div>' for p, v in sorted(d.items(), key=lambda x: -x[1]))
    note = f'<div class="hl">{hl}</div>' if hl else ''
    return f'<div class="st"><h3>{t}</h3>{rows}{note}</div>'
gap = ST[3][1]['ALP'] - ST[3][1]['GRN']
vis = (f'<div class="pn"><div class="ct">How the count could run<span>Atlas projection on the VEC count so far ({pct}% of enrolment)</span></div>'
       + stage(*ST[0]) + stage(ST[2][0], ST[2][1], 'Three candidates within 200 votes') + stage(ST[3][0], ST[3][1], f'Labor and the Greens {gap} votes apart for the final spot') +
       '<div class="fin"><div><h4>If Labor makes the final two</h4><div class="pair"><i style="width:51.6%;background:' + COL['ALP'] + '">Labor 51.6</i><i style="width:48.4%;background:' + COL['LIB'] + '">48.4</i></div></div>'
       '<div><h4>If the Greens make it</h4><div class="pair"><i style="width:52.6%;background:' + COL['GRN'] + '">Greens 52.6</i><i style="width:47.4%;background:' + COL['LIB'] + '">47.4</i></div></div></div></div>'
       f'<div class="fine">Projection, not a result. VEC first preferences to 8:30 pm Sunday; preferences modelled from past counts and tuned to this year\'s two-candidate counts. A {gap}-vote gap is far inside the model\'s margin of error. '
       'The VEC\'s three-candidate count (Labor, Liberal, Greens) will settle who makes the final two.</div>')
CSS = (f'.vis{{margin:12px 0 8px;justify-content:flex-start}}.pn{{background:#fff;border:1px solid {LINE};border-radius:18px;padding:14px 20px 14px}}'
       f'.ct{{font-size:20px;font-weight:800;color:{NAVY}}}.ct span{{display:block;font-weight:500;color:{MUTED};font-size:14px;margin-top:2px}}'
       f'.st{{margin-top:12px;padding-top:8px;border-top:1px solid #F1EDE4}}.st h3{{font-size:15px;color:{NAVY};margin:0 0 4px}}'
       f'.r{{display:grid;grid-template-columns:100px 1fr 70px;gap:10px;align-items:center;margin-top:3px}}.r span{{font-size:15px;font-weight:700;color:{INK}}}.r .t{{height:16px;background:#F4F1EA;border-radius:3px;position:relative}}.r i{{position:absolute;left:0;top:0;bottom:0;border-radius:3px}}.r b{{text-align:right;font-size:15px;color:{INK};font-variant-numeric:tabular-nums}}'
       f'.hl{{display:inline-block;margin-top:5px;font-size:14px;font-weight:800;color:{NAVY};background:#FFF3C4;border-radius:6px;padding:2px 8px}}'
       f'.fin{{display:flex;gap:14px;margin-top:14px;padding-top:10px;border-top:1px solid {LINE}}}.fin>div{{flex:1}}.fin h4{{font-size:14px;color:{MUTED};margin:0 0 5px}}'
       f'.pair{{display:flex;height:30px;border-radius:5px;overflow:hidden}}.pair i{{font-style:normal;color:#fff;font-weight:800;font-size:14px;display:flex;align-items:center;padding:0 8px;white-space:nowrap}}.pair i:last-child{{justify-content:flex-end}}')
card('h47_williamstown_three_way', 'Williamstown: a three-way photo finish', 'Could the Greens win Williamstown from third on first preferences?',
     f'On our projection it\'s that close. One Nation\'s preferences lift the Liberal clear, leaving Labor and the Greens fewer than 20 votes apart for the final spot, and either would likely beat the Liberal.',
     vis, 'Every booth, every seat.', foot_a='Live at', h1=62, css=CSS)
cards.done()
alt = (f'Election Booth Atlas card titled "Williamstown: a three-way photo finish". Could the Greens win from third on first preferences? On the Atlas projection, it is that close. '
       'How the count could run, on the VEC count so far: first preferences Liberal 8,053, Labor 7,806, Greens 6,200, One Nation 5,824. After the Socialists are excluded: Liberal 8,350, Labor 8,198, Greens 7,615, One Nation 5,993. '
       'After the Socialists, West Party and Briffa: Labor 10,213, Liberal 10,021, Greens 10,016, One Nation 6,690, three candidates within 200 votes. '
       f'After One Nation: Liberal 14,577, Labor 11,192, Greens 11,173, Labor and the Greens {gap} votes apart for the final spot. '
       'If Labor makes the final two, Labor 51.6, Liberal 48.4; if the Greens make it, Greens 52.6, Liberal 47.4. '
       f'Projection, not a result: VEC first preferences to 8:30 pm Sunday, preferences modelled; a {gap}-vote gap is far inside the margin of error. The VEC\'s three-candidate count will settle it.')
alt_x = (f'Card: "Williamstown: a three-way photo finish" (Atlas projection, not a result). After minor candidates: Labor 10,213, Liberal 10,021, Greens 10,016. After One Nation\'s preferences: Liberal 14,577, Labor 11,192, Greens 11,173, so Labor and the Greens are {gap} votes apart for the final spot. '
         'Final two: Labor 51.6 v Liberal 48.4, or Greens 52.6 v Liberal 47.4. VEC count to 8:30 pm Sunday; the VEC\'s three-candidate count will settle it.')
json.dump(dict(alt=alt, alt_x=alt_x, gap=gap, pct=pct), open('h47.json', 'w')); print(len(alt), len(alt_x), pct)
