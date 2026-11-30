"""Batch 104: h66 Prahran. VEC count to 8:45 pm Monday 30 Nov (latest.json fetched 09:53 UTC): VEC two-candidate count Greens v Liberal, its split by vote type,
estimated votes still to come (Atlas pools: early from VEC early-voting statistics, postal from applications, absent and provisional from 2022), Atlas projection (rows_live_0953.json, live-site model)."""
import json
import cards
from cards import card, NAVY, INK, MUTED, LINE, COL
D = json.load(open('/tmp/claude-0/sp/eba/site/data/live/latest.json'))['contests']['vic-prahran']
G, L = 'vic-prahran-13', 'vic-prahran-4'
t = {x['candidate_id']: x['votes'] for x in D['tcp_total']}; T2 = t[G] + t[L]
agg = {}
for b in D['booths'].values():
    a = agg.setdefault(b['type'], [0, 0])
    a[0] += b.get('tcp', {}).get(G, 0); a[1] += b.get('tcp', {}).get(L, 0)
R = {r['cid']: r for r in json.load(open('/tmp/claude-0/sp/rows_live_0953.json'))}['vic-prahran']
pw, pg = R['pair'][0][2], R['pair'][1][2]
fp = {k['candidate_id']: k['fp_votes'] for k in D['candidates']}; FT = sum(fp.values())
come = [('Early votes', 22890 - 16112, 'from the VEC’s early-voting figures'), ('Postal votes', 8724 - 2777, 'at most: applications not yet returned'), ('Absent votes', 3353, 'as many as in 2022'), ('Provisional', 207, 'as in 2022')]
GC, LC = COL['GRN'], COL['LIB']
def pair_bar(g, l, gl, ll):
    s = 100 * g / (g + l)
    return (f'<div class="pb"><i style="width:{s:.2f}%;background:{GC}"></i><i style="width:{100 - s:.2f}%;background:{LC}"></i><u></u></div>'
            f'<div class="pl"><span style="color:{GC}">{gl}</span><span style="color:{LC}">{ll}</span></div>')
top = (f'<div class="bx"><div class="h">The VEC’s count so far · {T2:,} votes</div>'
       + pair_bar(t[G], t[L], f'Di Camillo (Greens) <b>{t[G]:,}</b> · {100 * t[G] / T2:.1f}%', f'<b>{t[L]:,}</b> · {100 * t[L] / T2:.1f}% Westaway (Liberal)')
       + f'<div class="nb">Greens ahead by <b>{t[G] - t[L]} votes</b>.</div></div>')
rows = ''
for k, lab in [('ordinary', 'Election-day booths'), ('early', 'Early votes'), ('postal', 'Postal votes')]:
    g, l = agg[k]; s = 100 * g / (g + l)
    rows += (f'<div class="vr"><div class="vl">{lab}<span>{g + l:,} counted</span></div><div class="vb"><i style="width:{s:.1f}%;background:{GC}"></i><i style="width:{100 - s:.1f}%;background:{LC}"></i><u></u></div>'
             f'<div class="vn">{s:.0f}% Greens</div></div>')
mid = f'<div class="bx"><div class="h">Greens share, by vote type</div>{rows}</div>'
crow = ''.join(f'<div class="cr"><b>~{round(n, -2) if n > 500 else round(n, -2):,.0f}</b><span>{lab}</span><em>{why}</em></div>' for lab, n, why in come)
tot_come = sum(n for _, n, _ in come)
bot = (f'<div class="two"><div class="bx"><div class="h">Still to come · about {round(tot_come, -3):,.0f}</div>{crow}</div>'
       f'<div class="bx pj"><div class="h">Our projection</div><div class="big" style="color:{LC}">{pw:.1f}</div><div class="who" style="color:{LC}">Westaway (Liberal)</div>'
       f'<div class="big sm" style="color:{GC}">{pg:.1f}</div><div class="who" style="color:{GC}">Di Camillo (Greens)</div><div class="tag">Liberal ahead · not called</div></div></div>')
vis = top + mid + bot + ('<div class="fine">VEC count to 8:45 pm Monday. Two-candidate votes only (the VEC hasn’t run every postal through its two-candidate count yet). '
                         'Still to come is our estimate; not every postal application comes back. Projection: Election Booth Atlas model. Estimates, not results.</div>')
CSS = (f'.vis{{margin:10px 0 0;display:block}}.bx{{background:#fff;border:1px solid {LINE};border-radius:16px;padding:14px 20px 14px;margin-bottom:12px}}'
       f'.h{{font-size:15px;font-weight:800;color:{MUTED};text-transform:uppercase;letter-spacing:.04em;margin-bottom:10px}}'
       f'.pb{{display:flex;height:34px;border-radius:6px;overflow:hidden;position:relative}}.pb u,.vb u{{position:absolute;left:50%;top:-4px;bottom:-4px;border-left:2px dashed {NAVY}}}'
       f'.pl{{display:flex;justify-content:space-between;font-size:20px;margin-top:8px;font-weight:600}}.pl b{{font-weight:800}}.nb{{font-size:20px;color:{INK};margin-top:6px}}.nb b{{color:{NAVY}}}'
       f'.vr{{display:grid;grid-template-columns:230px 1fr 150px;gap:14px;align-items:center;margin:7px 0}}.vl{{font-size:20px;font-weight:700;color:{INK}}}.vl span{{display:block;font-size:14px;color:{MUTED};font-weight:500}}'
       f'.vb{{display:flex;height:22px;border-radius:4px;overflow:hidden;position:relative}}.vn{{font-size:21px;font-weight:800;text-align:right;color:{NAVY}}}'
       f'.two{{display:grid;grid-template-columns:1.35fr 1fr;gap:12px}}.two .bx{{margin-bottom:0}}.cr{{display:grid;grid-template-columns:96px 1fr;column-gap:10px;margin:5px 0}}.cr b{{font-size:22px;color:{NAVY};font-variant-numeric:tabular-nums;grid-row:span 2}}.cr span{{font-size:18px;font-weight:700;color:{INK}}}.cr em{{font-style:normal;font-size:13px;color:{MUTED}}}'
       f'.pj{{text-align:center}}.big{{font-size:58px;font-weight:800;line-height:1;font-variant-numeric:tabular-nums}}.big.sm{{font-size:40px;margin-top:10px}}.who{{font-size:17px;font-weight:700}}.tag{{margin-top:10px;display:inline-block;font-size:14px;font-weight:700;color:{MUTED};border:1px dashed {MUTED};border-radius:20px;padding:3px 12px}}'
       f'.fine{{font-size:13px;color:{MUTED};line-height:1.35;margin-top:10px}}')
card('h66_prahran', 'Prahran', 'Who’s ahead?',
     f'The Greens lead the VEC’s count by <b>{t[G] - t[L]} votes</b>. But about {round(tot_come, -3):,.0f} votes are still to come, and early and postal votes have leaned Liberal. Our projection has <b>Westaway ahead</b>.',
     vis, 'Every booth, every count.', foot_a='Live at', h1=84, css=CSS + '.vis>*{zoom:1.06}')
cards.done()
print(t, agg, pw, pg, tot_come)
