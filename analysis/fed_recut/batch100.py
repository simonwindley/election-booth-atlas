"""Batch 100: h63 votes and seats. Statewide first preferences (VEC count to 5:35 pm Monday 30 Nov, latest_0635.json, all 88 districts);
'first past the post' = the candidate leading on first preferences in each district so far; projection = rows_0635.json (refit calibration)."""
import json
import cards
from cards import card, NAVY, INK, MUTED, LINE, COL
D = json.load(open('/tmp/claude-0/sp/latest_0635.json'))['contests']; R = {r['cid']: r for r in json.load(open('/tmp/claude-0/sp/rows_0635.json'))}
grp = lambda p: 'COAL' if p in ('LIB', 'NAT') else p
fp, fptp, proj, tot = {}, {}, {}, 0
for cid, c in D.items():
    for k in c['candidates']:
        g = grp(k['party']); fp[g] = fp.get(g, 0) + k['fp_votes']; tot += k['fp_votes']
    top = max(c['candidates'], key=lambda k: k['fp_votes']); g = grp(top['party']); fptp[g] = fptp.get(g, 0) + 1
    w = grp(R[cid]['pair'][0][1]); proj[w] = proj.get(w, 0) + 1
C2 = dict(COL); C2['COAL'] = COL.get('LIB'); C2['IND'] = '#7A7F8A'
NM = {'COAL': 'Coalition', 'ONP': 'One Nation', 'ALP': 'Labor', 'GRN': 'Greens', 'VSP': 'Socialists', 'IND': 'Independents'}
P = ['COAL', 'ONP', 'ALP', 'GRN', 'VSP', 'IND']
rows = ''
for p in P:
    v = 100 * fp[p] / tot; a = fptp.get(p, 0); b = proj.get(p, 0); col = C2[p]
    bar = lambda n, op: f'<div class="t"><i style="width:{100 * n / 88:.1f}%;background:{col};opacity:{op}"></i></div>'
    rows += (f'<div class="pr"><div class="nm" style="color:{col if p != "VSP" else NAVY}">{NM[p]}</div>'
             f'<div class="vv"><b>{v:.1f}%</b><span>of first preferences</span></div>'
             f'<div class="ss"><div class="sl"><em>First past the post</em>{bar(a, .45)}<b>{a}</b></div><div class="sl"><em>With preferences</em>{bar(b, 1)}<b>{b}</b></div></div></div>')
coal_share = 100 * proj['COAL'] / 88
vis = (f'<div class="box"><div class="hd"><span></span><span>Votes</span><span>Seats of 88</span></div>{rows}</div>'
       f'<div class="nt">Preferences cost One Nation the most: it leads on first preferences in <b>{fptp["ONP"]} seats</b> but is ahead after preferences in <b>{proj["ONP"]}</b>. The Coalition gains {proj["COAL"] - fptp["COAL"]} and the Greens {proj["GRN"] - fptp["GRN"]}.</div>'
       '<div class="fine">VEC count to 5:35 pm Monday, all 88 districts. First past the post: who leads on first preferences in each district so far, assuming people voted the same way. With preferences: our projection, with the votes still to come, the registered how-to-vote cards and the VEC’s two-candidate counts so far. Estimates, not results.</div>')
CSS = (f'.vis{{margin:12px 0 4px;justify-content:flex-start}}.box{{background:#fff;border:1px solid {LINE};border-radius:16px;padding:10px 20px 14px}}'
       f'.hd{{display:grid;grid-template-columns:170px 170px 1fr;font-size:13px;font-weight:800;color:{MUTED};text-transform:uppercase;letter-spacing:.03em;padding-bottom:4px;border-bottom:1px solid {LINE}}}'
       f'.pr{{display:grid;grid-template-columns:170px 170px 1fr;align-items:center;padding:9px 0;border-bottom:1px solid #F1EDE4}}.pr:last-child{{border-bottom:0}}'
       f'.nm{{font-size:23px;font-weight:800}}.vv b{{display:block;font-size:30px;font-weight:800;color:{INK};line-height:1;font-variant-numeric:tabular-nums}}.vv span{{font-size:13px;color:{MUTED}}}'
       f'.sl{{display:grid;grid-template-columns:150px 1fr 40px;gap:8px;align-items:center;margin:3px 0}}.sl em{{font-style:normal;font-size:14px;color:{MUTED}}}.sl .t{{height:15px;background:#F1EDE4;border-radius:3px;position:relative}}.sl .t i{{position:absolute;left:0;top:0;bottom:0;border-radius:3px}}.sl b{{font-size:19px;text-align:right;color:{INK};font-variant-numeric:tabular-nums}}'
       f'.nt{{font-size:19px;color:{INK};line-height:1.35;margin-top:12px}}.nt b{{color:{NAVY}}}')
card('h63_votes_seats', 'Votes and seats', 'What would first past the post have changed?',
     f'One Nation won <b>{100 * fp["ONP"] / tot:.0f}%</b> of first preferences. If seats went to whoever leads on first preferences, it would win {fptp["ONP"]} seats; with preferences, our projection has it ahead in just {proj["ONP"]}.',
     vis, 'Every booth, every count.', foot_a='Live at', h1=80, css=CSS + '.vis>*{zoom:1.12}')
cards.done()
print({p: (round(100 * fp[p] / tot, 1), fptp.get(p, 0), proj.get(p, 0)) for p in P})
print([c['name'] for cid, c in D.items() if grp(max(c['candidates'], key=lambda k: k['fp_votes'])['party']) in ('ONP', 'IND')])
