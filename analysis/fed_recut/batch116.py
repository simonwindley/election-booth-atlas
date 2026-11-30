"""Batch 116: h78 the independents' patches. Four seats where an independent took over a fifth of first preferences (feed 12:42 UTC 30 Nov, VEC count
to 9:25 pm Monday). Booth dots shaded by the independent's share (election-day booths, 80+ formal votes); projections from rows_live_1242.json."""
import json, gzip, re, math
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
PN = {'LIB': 'Liberal', 'NAT': 'Nationals', 'ONP': 'One Nation', 'IND': 'Independent', 'ALP': 'Labor', 'GRN': 'Greens'}
RAMP = [(15, '#EDE7F3'), (25, '#C9B8E0'), (35, '#9C7FC6'), (45, '#6C4BA6'), (101, '#45307A')]
colr = lambda v: next(k for t, k in RAMP if v < t)
fix = lambda s: s.replace('Mckeeman', 'McKeeman').replace('Mccurdy', 'McCurdy')
SEATS = [('vic-benambra', 'Mckeeman'), ('vic-hawthorn', 'Ibuki'), ('vic-kew', 'Torney'), ('vic-ovens-valley', 'Manning')]
panels = ''; summary = []
for cid, sur in SEATS:
    c = L[cid]; me = next(x for x in c['candidates'] if x['surname'] == sur)
    FT = sum(x['fp_votes'] or 0 for x in c['candidates']); share = 100 * me['fp_votes'] / FT
    rank = 1 + sum(1 for x in c['candidates'] if (x['fp_votes'] or 0) > me['fp_votes'])
    pts = []
    for b in c['booths'].values():
        if b['type'] != 'ordinary' or not b.get('fp'): continue
        t = sum(b['fp'].values()); ll = GEO.get(b['booth_id']) or c22.get((cid, nk(b['name'])))
        if t < 80 or not ll: continue
        pts.append((ll[1], ll[0], 100 * b['fp'].get(me['candidate_id'], 0) / t, t, b['name']))
    best = max(pts, key=lambda p: p[2])
    dots = [(p[0], p[1], colr(p[2]), 3 + 4 * math.sqrt(p[3] / 1500)) for p in sorted(pts, key=lambda p: -p[3])]
    m = seatmap('vic_la_2022', cid, dots, [], W=440, H=215, pad=12)
    pr = R[cid]['pair']; inpair = any(x[0] == sur for x in pr)
    proj = (f'Projected after preferences: {fix(pr[0][0])} ({PN.get(pr[0][1], pr[0][1])}) {pr[0][2]:.1f}, {fix(sur)} {next(x[2] for x in pr if x[0] == sur):.1f}' if inpair
            else f'Projected final two: {fix(pr[0][0])} ({PN.get(pr[0][1])}) v {fix(pr[1][0])} ({PN.get(pr[1][1])})')
    panels += (f'<div class="pn"><div class="hd"><b>{c["name"]}</b><span>{me["given_name"]} {fix(me["surname"])}</span></div>{m}'
               f'<div class="st"><div><em>{share:.1f}%</em><small>first preferences, {["", "1st", "2nd", "3rd", "4th"][rank]}</small></div><div><em>{best[2]:.0f}%</em><small>best booth: {best[4]}</small></div></div>'
               f'<div class="pr">{proj}</div></div>')
    summary.append((c['name'], fix(f'{me["given_name"]} {me["surname"]}'), round(share, 1), rank, best[4], round(best[2]), proj))
vis = (f'<div class="g2">{panels}</div><div class="lg">' + ''.join(f'<span><i style="background:{k}"></i>{l}</span>' for l, k in zip(['under 15%', '15–25', '25–35', '35–45', '45%+'], [k for t, k in RAMP]))
       + '<em>the independent’s share at each election-day booth</em></div>'
       '<div class="fine">VEC first preferences counted so far, count to 9:25 pm Monday; booths with 80+ formal votes. Projections: Election Booth Atlas model, including the votes still to come. Estimates, not results.</div>')
CSS = (f'.vis{{margin:10px 0 6px}}.g2{{display:grid;grid-template-columns:1fr 1fr;gap:10px}}.pn{{background:#fff;border:1px solid {LINE};border-radius:14px;padding:8px 12px 10px}}'
       f'.hd{{display:flex;justify-content:space-between;align-items:baseline}}.hd b{{font-size:22px;color:{NAVY}}}.hd span{{font-size:15px;color:#6C4BA6;font-weight:700}}'
       f'.st{{display:grid;grid-template-columns:1fr 1fr;gap:6px;margin-top:4px}}.st em{{font-style:normal;font-size:26px;font-weight:800;color:{NAVY}}}.st small{{display:block;font-size:12.5px;color:{MUTED}}}'
       f'.pr{{font-size:13px;color:{INK};margin-top:4px;line-height:1.3}}.lg{{display:flex;flex-wrap:wrap;gap:6px 14px;font-size:13.5px;color:{INK};justify-content:center;margin-top:8px}}'
       f'.lg i{{display:inline-block;width:11px;height:11px;border-radius:50%;margin-right:5px}}.lg em{{font-style:normal;color:{MUTED}}}.fine{{margin-top:6px}}')
card('h78_independents', 'Independent patches', 'Where did the independents do best?',
     'Four independents took over a fifth of the vote, each with a home patch of booths. In Benambra, Lachie McKeeman is within reach.',
     vis, 'How did your booth vote?', foot_a='Find out at', h1=76, css=CSS)
cards.done()
print(json.dumps(summary, indent=0))
