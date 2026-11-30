"""Batch 94: h55 the typical voter's neighbourhood. Each party's 2026 first preferences (VEC count to 9:28 am Mon 30 Nov) spread over the 2021 Census
profile of each booth's nearest area, weighted by that party's votes there (party_profile.json, 1,454 election-day booths). Areas, not individuals."""
import json
import cards
from cards import card, NAVY, INK, MUTED, LINE, COL
P = json.load(open('/tmp/claude-0/sp/party_profile.json'))
PARTIES = [('ALP', 'Labor'), ('COAL', 'Coalition'), ('GRN', 'Greens'), ('ONP', 'One Nation'), ('VSP', 'Socialists')]
ROWS = [('age_median', 'Median age', lambda v: f'{v:.1f}'), ('income_household_median', 'Household income, $/week', lambda v: f'${v:,.0f}'),
        ('bachelor_or_higher', 'University degree', lambda v: f'{100 * v:.0f}%'), ('certificate', 'Trade certificate', lambda v: f'{100 * v:.0f}%'),
        ('owned_outright', 'Home owned outright', lambda v: f'{100 * v:.0f}%'), ('rented', 'Renting', lambda v: f'{100 * v:.0f}%'),
        ('flat_apartment', 'Flats and apartments', lambda v: f'{100 * v:.0f}%'), ('born_overseas', 'Born overseas', lambda v: f'{100 * v:.0f}%'),
        ('industry_agriculture_forestry_and_fishing', 'Work in farming', lambda v: f'{100 * v:.1f}%'), ('travel_public_transport', 'Commute by public transport', lambda v: f'{100 * v:.1f}%')]
def hexa(hx, a): h = hx.lstrip('#'); return f'rgba({int(h[0:2], 16)},{int(h[2:4], 16)},{int(h[4:6], 16)},{a:.2f})'
head = '<tr><th></th>' + ''.join(f'<th style="color:{COL[k] if k != "VSP" else NAVY}">{n}</th>' for k, n in PARTIES) + '<th class="vic">All voters</th></tr>'
body = ''
for key, lab, f in ROWS:
    vals = [P[k][key] for k, _ in PARTIES]; avg = P['ALL'][key]; hi, lo = max(vals), min(vals)
    tds = ''
    for (k, _), v in zip(PARTIES, vals):
        rel = (v - avg) / avg if avg else 0; a = min(0.55, abs(rel) * 1.6)
        bg = hexa(COL[k] if k != 'VSP' else '#141414', a) if rel > 0 else 'transparent'
        cls = ' hi' if v == hi else (' lo' if v == lo else '')
        tds += f'<td class="{cls.strip()}" style="background:{bg}">{f(v)}</td>'
    body += f'<tr><th>{lab}</th>{tds}<td class="vic">{f(avg)}</td></tr>'
PERS = [('ONP', 'One Nation', 'Outer and regional: the fewest degrees (22%), the most trade certificates and farm work, and the lowest incomes.'),
        ('GRN', 'Greens', 'Inner and educated: one in three with a degree, more renters and apartments, the highest incomes.'),
        ('VSP', 'Socialists', 'The youngest: the most renters (31%), apartments and public transport.'),
        ('ALP', 'Labor', 'Multicultural suburbs: three in ten born overseas, close to average on most else.'),
        ('COAL', 'Coalition', 'Older home owners, a little above average on income, more regional than Labor.')]
pers = ''.join(f'<div class="ps"><b style="color:{COL[k] if k != "VSP" else NAVY}">{n}</b> {t}</div>' for k, n, t in PERS)
vis = (f'<table class="pt">{head}{body}</table><div class="pers">{pers}</div>'
       '<div class="fine">Areas, not individual voters: the 2021 Census profile of the area nearest each election-day booth (1,454), averaged over each party’s first-preference votes there (VEC count to 9:28 am Monday). Shading: above the figure for all voters; bold: the highest of the five, underline: the lowest.</div>')
CSS = (f'.vis{{margin:12px 0 4px;justify-content:flex-start}}.pt{{width:100%;border-collapse:separate;border-spacing:3px;background:#fff;border:1px solid {LINE};border-radius:14px;padding:8px 10px}}'
       f'.pt th{{font-size:16px;font-weight:800;text-align:center;padding:4px 2px}}.pt tr th:first-child{{text-align:left;font-size:16.5px;font-weight:700;color:{INK};width:250px}}'
       f'.pt td{{text-align:center;font-size:20px;color:{INK};padding:8px 2px;border-radius:6px;font-variant-numeric:tabular-nums}}.pt td.hi{{font-weight:800;color:{NAVY}}}.pt td.lo{{text-decoration:underline;text-underline-offset:3px}}'
       f'.pt .vic{{color:{MUTED};font-weight:600}}.pers{{margin-top:10px}}.ps{{font-size:18px;line-height:1.32;color:{INK};margin-top:8px}}.ps b{{font-weight:800}}')
card('h55_typical_voter', 'The typical voter’s neighbourhood', 'What does the area around each party’s voters look like?',
     'Spread each party’s votes over the census profile of every booth’s area, and five different Victorias appear.',
     vis, 'Every booth, every count.', foot_a='Live at', h1=64, css=CSS)
cards.done()
