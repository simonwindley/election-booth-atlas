"""Batch 93: h54 who voted for whom. Each election-day booth's 2026 first preferences (VEC count to 9:28 am Mon 30 Nov, bx.json) against the
2021 Census for the area nearest it (demog_booth_vic2022, by venue), 1,454 booths; booths split into fifths by each census measure (weighted by votes),
the party's first-preference share in each fifth (census_party.json)."""
import json
import cards
from cards import card, NAVY, INK, MUTED, LINE, COL
R = {P: {k: m for g, l, k, m in v} for P, v in json.load(open('/tmp/claude-0/sp/census_party.json')).items()}
ROWS = [
 ('ONP', 'One Nation', 'bachelor_or_higher', 'share with a university degree', 'occupation_technicians_and_trades_workers', 'more trades workers'),
 ('GRN', 'Greens', 'bachelor_or_higher', 'share with a university degree', 'flat_apartment', 'more flats and apartments'),
 ('COAL', 'Coalition', 'owned_outright', 'share of homes owned outright', 'age_median', 'older areas'),
 ('ALP', 'Labor', 'born_overseas', 'share born overseas', 'unemployment_rate', 'higher unemployment'),
 ('VSP', 'Victorian Socialists', 'rented', 'share renting', 'adults_18_34', 'more young adults'),
]
def row(P, name, k, lab, k2, lab2):
    m = R[P][k]; m2 = R[P][k2]; mx = max(m) * 1.04; dp = 1 if max(m) < 10 else 0
    bars = ''.join(f'<div class="qb"><i style="height:{100 * v / mx:.1f}%;background:{COL[P]};opacity:{0.45 + 0.1 * j:.2f}"></i><b>{v:.{dp}f}</b></div>' for j, v in enumerate(m))
    return (f'<div class="rw"><div class="tx"><h3 style="color:{COL[P] if P != "VSP" else NAVY}">{name}</h3><p>By {lab}: <b>{m[0]:.{dp}f}%</b> in the lowest fifth of booths, <b>{m[4]:.{dp}f}%</b> in the highest.</p>'
            f'<p class="also">Also stronger with {lab2}: {m2[0]:.{dp}f}% → {m2[4]:.{dp}f}%</p></div>'
            f'<div class="ch"><div class="qs">{bars}</div><div class="ax"><span>lowest</span><span>highest</span></div></div></div>')
vis = (''.join(row(*r) for r in ROWS) +
       '<div class="fine">Areas, not individual voters: each election-day booth’s first preferences (VEC count to 9:28 am Monday) against the 2021 Census for the area nearest it, 1,454 booths, split into fifths by each measure (weighted by votes). Bars: the party’s first-preference share in each fifth, each party on its own scale.</div>')
CSS = (f'.vis{{margin:14px 0 6px;justify-content:flex-start}}.rw{{display:flex;gap:18px;align-items:center;background:#fff;border:1px solid {LINE};border-radius:14px;padding:8px 16px;margin-top:8px}}'
       f'.tx{{flex:1;min-width:0}}.tx h3{{font-size:24px;font-weight:800;line-height:1.1}}.tx p{{font-size:16.5px;color:{INK};line-height:1.3;margin-top:3px}}.tx p b{{color:{NAVY}}}.tx p.also{{font-size:15px;color:{MUTED}}}'
       f'.ch{{flex:0 0 280px}}.qs{{display:flex;gap:6px;align-items:flex-end;height:96px}}.qb{{flex:1;height:100%;display:flex;flex-direction:column;justify-content:flex-end;align-items:center}}'
       f'.qb i{{display:block;width:100%;border-radius:4px 4px 0 0}}.qb b{{font-size:13px;color:{INK};font-weight:700;margin-top:2px;font-variant-numeric:tabular-nums}}'
       f'.ax{{display:flex;justify-content:space-between;font-size:13px;color:{MUTED};margin-top:2px}}')
card('h54_who_voted', 'Who voted for whom', 'Where did each party do best, and worst?',
     'Education split the vote most: One Nation took <b>37%</b> in the booths with the fewest graduates and <b>7%</b> in those with the most. The Greens ran the other way.',
     vis, 'Every booth, every count.', foot_a='Live at', h1=72, css=CSS)
cards.done()
