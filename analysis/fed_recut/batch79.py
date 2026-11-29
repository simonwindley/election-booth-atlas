"""Batch 79: h40 How much hinges on One Nation? The 2026 state vote on 2024 federal lines (federal-equivalent re-cut) with One Nation scaled
from its 2025 federal level to its 2026 state level, keeping its map; the difference goes back to the parties that lost ground in each division
(2022 -> 2026 state, same lines). Scenarios, not forecasts. Inputs ../fed/tcp_onp{6,10,15}.json, ../fed/tcp_local_ind.json, ../fed/fed_fp_*.json."""
import json, collections, datetime as dt
import cards
from cards import card, NAVY, INK, MUTED, LINE, COL
FD = '/tmp/claude-0/sp/fed/'
L = json.load(open('/tmp/claude-0/sp/eba/site/data/live/latest.json'))
TS = (dt.datetime.fromisoformat(L['fetched_at']) + dt.timedelta(hours=11)).strftime('%-I:%M %p').lower()
B = json.load(open(FD + 'fed_fp_local.json'))['divisions']; A = json.load(open(FD + 'fed_fp_vic2022_fed_2024.json'))['divisions']
tA, tB = collections.Counter(), collections.Counter()
for d in B:
    for p, n in A[d]['fp'].items(): tA[p] += n
    for p, n in B[d]['fp'].items(): tB[p] += n
sA, sB = sum(tA.values()), sum(tB.values()); ch = {p: 100 * tB[p] / sB - 100 * tA[p] / sA for p in ('ONP', 'ALP', 'COAL', 'GRN')}
ONP26 = 100 * tB['ONP'] / sB
SC = [(6, 'tcp_onp6.json', 'about its 2025 federal vote'), (10, 'tcp_onp10.json', ''), (15, 'tcp_onp15.json', ''), (round(ONP26), 'tcp_local_ind.json', 'its 2026 state vote so far')]
ORD = ['COAL', 'IND', 'GRN', 'ALP']; PN = {'COAL': 'Coalition', 'ALP': 'Labor', 'GRN': 'Greens', 'IND': 'Independent'}
rows = []
for lv, f, note in SC:
    T = json.load(open(FD + f)); c = collections.Counter(v['tcp'][0][0] for v in T.values()); rows.append((lv, note, c))
    print(lv, dict(c))
bar = lambda c: ''.join(f'<i style="width:{100 * c[p] / 38:.2f}%;background:{COL[p]}">{c[p] if c[p] >= 2 else ""}</i>' for p in ORD if c[p])
sc = f'<div class="sr mk"><div></div><div class="mkb"><span>20 seats: a majority of 38 ▾</span></div></div>' + ''.join(f'<div class="sr"><div class="sl"><b>One Nation {lv}%</b><small>{note}</small></div><div class="sb">{bar(c)}</div></div>' for lv, note, c in rows)
lg = ''.join(f'<span><i style="background:{COL[p]}"></i>{PN[p]}</span>' for p in ORD)
vis = (f'<div class="pn"><div class="ct">Federal seats, 38 in all, at four levels of One Nation support<span>2026 state vote on federal lines; One Nation scaled, everything else from the count so far</span></div>{sc}'
       f'<div class="lg">{lg}</div></div>'
       f'<div class="row2"><div class="pn k"><div class="kk"><b>Same map, bigger.</b> One Nation\'s state vote by federal division lines up almost exactly with its 2025 Senate vote, about five times higher.</div></div>'
       f'<div class="pn k"><div class="kk"><b>Matched Labor\'s fall.</b> On the same lines since 2022: One Nation {ch["ONP"]:+.0f} points, Labor {ch["ALP"]:+.0f}, Coalition {ch["COAL"]:+.0f}. One Nation preferences then flow mostly to the Coalition.</div></div>'
       f'<div class="pn k"><div class="kk"><b>The open question</b> is whether that holds at a federal election. That is for federal polling to say, not a state count.</div></div></div>'
       f'<div class="fine">VEC first preferences to {TS} Melbourne time, re-cut onto the 2024 federal divisions (sitting federal independents adjusted). One Nation scaled in every division by the same factor; '
       f'the difference returned to the parties that lost ground there since 2022, which assumes votes go back where they came from. Scenarios, not forecasts.</div>')
CSS = (f'.vis{{margin:12px 0 8px;justify-content:flex-start;gap:12px}}.row2{{display:flex;gap:12px}}.pn{{background:#fff;border:1px solid {LINE};border-radius:18px;padding:14px 18px 12px}}'
       f'.ct{{font-size:19px;font-weight:800;color:{NAVY};margin-bottom:6px}}.ct span{{display:block;font-weight:500;color:{MUTED};font-size:14px}}'
       f'.sr{{display:grid;grid-template-columns:200px 1fr;gap:12px;align-items:center;margin-top:18px}}.sl b{{display:block;font-size:19px;color:{COL["ONP"]}}}.sl small{{font-size:13px;color:{MUTED}}}'
       f'.sb{{position:relative;display:flex;height:52px;border-radius:7px;overflow:hidden}}.sb i{{display:flex;align-items:center;justify-content:center;color:#fff;font-style:normal;font-weight:800;font-size:17px}}'
       f'.sr.mk{{margin-top:10px}}.mkb{{position:relative;height:16px}}.mkb span{{position:absolute;left:{100 * 20 / 38:.2f}%;transform:translateX(-100%);font-size:13px;font-weight:700;color:{MUTED};white-space:nowrap;padding-right:2px;border-right:2px solid {MUTED};line-height:16px}}'
       f'.lg{{display:flex;gap:18px;font-size:14px;color:{INK};margin:14px 0 0 212px;flex-wrap:wrap}}.lg i{{display:inline-block;width:13px;height:13px;border-radius:3px;margin-right:6px;vertical-align:-1px}}.lg .mj{{color:{MUTED}}}'
       f'.pn.k{{flex:1}}.kk{{font-size:15px;line-height:1.4;color:{INK}}}.kk b{{color:{NAVY}}}')
lo, hi = rows[0][2], rows[-1][2]
card('h40_onp_hinge', 'How much hinges on One Nation?', 'Federal lines, four scenarios.',
     f'On the state count so far, One Nation\'s vote is the whole story. At its 2025 federal level, Labor and the Coalition would split Victoria\'s federal seats <b>{lo["ALP"]}–{lo["COAL"]}</b>. At its state level, the Coalition wins <b>{hi["COAL"]} of 38</b>.',
     vis, 'Every booth, every seat.', foot_a='Live at', h1=74, css=CSS)
cards.done()
alt = (f'Election Booth Atlas card titled "How much hinges on One Nation?": federal lines, four scenarios. Victoria\'s 38 federal seats from the 2026 state count so far, re-cut onto federal divisions, with One Nation\'s vote scaled: '
       + '; '.join(f'One Nation {lv}%{" (" + note + ")" if note else ""}: ' + ', '.join(f'{PN[p]} {c[p]}' for p in ORD if c[p]) for lv, note, c in rows)
       + f'. One Nation\'s state vote by division lines up almost exactly with its 2025 Senate vote, about five times higher. On the same lines since 2022: One Nation {ch["ONP"]:+.0f} points, Labor {ch["ALP"]:+.0f}, Coalition {ch["COAL"]:+.0f}; One Nation preferences flow mostly to the Coalition. '
       f'Whether that holds at a federal election is for federal polling to say. Scenarios, not forecasts: the difference is returned to the parties that lost ground in each division since 2022.')
alt_x = (f'Card: "How much hinges on One Nation?" Victoria\'s 38 federal seats from the 2026 state count re-cut onto federal lines, One Nation scaled: '
         + '; '.join(f'{lv}%: ' + ', '.join(f'{PN[p]} {c[p]}' for p in ORD if c[p]) for lv, note, c in rows)
         + f'. Its vote has the same map as its 2025 Senate vote, ~5x higher; since 2022 its rise has matched Labor\'s fall ({ch["ALP"]:+.0f}). Scenarios, not forecasts.')
json.dump(dict(alt=alt, alt_x=alt_x), open('h40.json', 'w')); print(len(alt), len(alt_x))
