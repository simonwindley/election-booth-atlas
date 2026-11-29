"""Batch 76: h37 The state vote on federal lines. 2026 state first preferences re-cut onto the 38 federal divisions (2024 boundaries), final two through the Atlas preference model, v the 2025 federal result. Inputs: ../fed/fed_compare.json (run ../fed/run.sh first)."""
import json, gzip, collections, datetime as dt
import cards
from cards import card, legend, vicmap, NAVY, INK, MUTED, LINE, COL
L = json.load(open('/mnt/user-data/uploads/Election Analyser/site/data/live/latest.json'))
TS = (dt.datetime.fromisoformat(L['fetched_at']) + dt.timedelta(hours=11)).strftime('%-I:%M %p %a').lower().replace('sun', 'Sunday').replace('mon', 'Monday').replace('tue', 'Tuesday').replace('wed', 'Wednesday').replace('thu', 'Thursday').replace('fri', 'Friday').replace('sat', 'Saturday')
X = json.load(open('/tmp/claude-0/sp/fed/fed_compare.json')); FX = json.load(open('/tmp/claude-0/sp/fed/fed_fp.json'))
PN = {'COAL': 'Coalition', 'ALP': 'Labor', 'GRN': 'Greens', 'IND': 'Independent', 'ONP': 'One Nation'}
w25 = collections.Counter(v['tcp25'][0][0] for v in X.values()); w26 = collections.Counter(v['tcp26'][0][0] for v in X.values())
cards._G = json.load(gzip.open('/tmp/claude-0/sp/eba/site/data/boundary_fed_2024.geojson.gz'))['features']
m25 = vicmap({k: COL[v['tcp25'][0][0]] for k, v in X.items()}, W=440, inset_w=175, shift=60)
m26 = vicmap({k: COL[v['tcp26'][0][0]] for k, v in X.items()}, W=440, inset_w=175, shift=60)
ORD = ['COAL', 'ALP', 'GRN', 'IND']
cnt = lambda C: ' · '.join(f'<b style="color:{COL[p]}">{PN[p]} {C[p]}</b>' for p in ORD if C[p])
close = sorted(X.values(), key=lambda v: v['tcp26'][0][1])[:6]
cl = ''.join(f'<div class="cr"><span>{v["name"].replace("Mcewen", "McEwen")}</span><div class="tw"><i style="width:{v["tcp26"][0][1]:.1f}%;background:{COL[v["tcp26"][0][0]]}"><em>{v["tcp26"][0][1]:.1f}</em></i><i style="flex:1;background:{COL[v["tcp26"][1][0]]}"><em>{v["tcp26"][1][1]:.1f}</em></i><u></u></div></div>' for v in close)
grn = [v['name'] for v in X.values() if v['tcp26'][0][0] == 'GRN']; alp = [v['name'] for v in X.values() if v['tcp26'][0][0] == 'ALP']; ind = [v['name'] for v in X.values() if v['tcp26'][0][0] == 'IND']
nb = sum(round(v['votes26'] * v['booth_share']) for v in FX['divisions'].values() for _ in [0]) if False else None
bv = sum(v['booth_votes'] for v in FX['divisions'].values()); sv = sum(v['shared_votes'] for v in FX['divisions'].values())
vis = (f'<div class="row2"><div class="pn"><div class="ct">2025 federal election<span>{cnt(w25)}</span></div>{m25}</div>'
       f'<div class="pn"><div class="ct">2026 state vote, re-cut<span>{cnt(w26)}</span></div>{m26}</div></div>'
       f'{legend([(PN[p], COL[p]) for p in ORD])}'
       f'<div class="row2"><div class="pn"><div class="ct">Closest on the re-cut<span>after preferences, our model</span></div>{cl}</div>'
       f'<div class="pn k"><div class="kk"><b>How:</b> each election-day booth is placed in the federal division it sits in ({100 * bv / (bv + sv):.0f}% of votes). Early, postal and other votes are shared by where each district\'s voters live (2021 census), each piece taking its own booths\' lean. </div>'
       f'<div class="kk"><b>Then:</b> sitting federal independents get the personal vote we measure for them, and each division goes through our preference model.</div><div class="kk"><b>Tested:</b> done this way, past state votes picked 35 of 39 federal winners (2022) and 32 of 38 (2019). The map holds up; the level moves with the federal mood.</div>'
       f'<div class="kk"><b>Not a forecast:</b> different election, different candidates. It shows where the state vote sits.</div></div></div>'
       f'<div class="fine">VEC first preferences to {TS} Melbourne time, counted so far. Federal divisions on 2024 boundaries; 2025 results from the AEC. Independents in each division counted as one candidate. Estimates, not an official count.</div>')
CSS = (f'.vis{{margin:10px 0 6px;justify-content:flex-start;gap:10px}}.row2{{display:flex;gap:12px}}.pn{{flex:1;background:#fff;border:1px solid {LINE};border-radius:18px;padding:10px 14px 8px}}'
       f'.ct{{font-size:18px;font-weight:800;color:{NAVY};margin-bottom:4px}}.ct span{{display:block;font-weight:600;color:{MUTED};font-size:14px}}.mlg{{margin-top:2px;font-size:17px}}'
       f'.cr{{display:grid;grid-template-columns:110px 1fr;gap:8px;align-items:center;margin-top:6px;font-size:15px;font-weight:700;color:{INK}}}'
       f'.tw{{display:flex;height:22px;border-radius:5px;overflow:hidden;position:relative}}.tw i{{display:flex;align-items:center;padding:0 7px;font-style:normal}}.tw i:last-of-type{{justify-content:flex-end}}.tw em{{font-style:normal;color:#fff;font-weight:800;font-size:13px}}.tw u{{position:absolute;left:50%;top:0;bottom:0;border-left:2px solid #fff}}'
       f'.pn.k{{display:flex;flex-direction:column;gap:8px;justify-content:center}}.kk{{font-size:13.5px;line-height:1.34;color:{INK}}}.kk b{{color:{NAVY}}}')
card('h37_federal_recut', 'The state vote on federal lines', 'What if this election were counted in federal seats?',
     f'On federal lines, the state count so far has the <b>Coalition ahead in {w26["COAL"]}</b> of 38, the Greens in {len(grn)} ({", ".join(grn)}), Labor in {len(alp)} ({", ".join(alp)}) and an independent in {len(ind)} ({", ".join(ind)}). At the 2025 federal election Labor won {w25["ALP"]}.',
     vis, 'Every booth, every seat.', foot_a='Live at', h1=66, css=CSS)
cards.done()
alt = (f'Election Booth Atlas card titled "The state vote on federal lines": what if this election were counted in federal seats? Two maps of Victoria\'s 38 federal divisions (2024 boundaries). '
       f'2025 federal election: ' + ', '.join(f'{PN[p]} {w25[p]}' for p in ORD if w25[p]) + '. 2026 state vote re-cut: ' + ', '.join(f'{PN[p]} {w26[p]}' for p in ORD if w26[p]) + f' (Greens: {", ".join(grn)}; Labor: {", ".join(alp)}; independent: {", ".join(ind)}). '
       f'Closest on the re-cut, after preferences: ' + ', '.join(f'{v["name"]} {PN[v["tcp26"][0][0]]} {v["tcp26"][0][1]:.1f} v {PN[v["tcp26"][1][0]]} {v["tcp26"][1][1]:.1f}' for v in close) + '. '
       f'Method: election-day booths placed in the federal division they sit in; early, postal and other votes shared by where each district\'s voters live (2021 census), each area keeping its own lean; sitting federal independents given the personal vote we measure for them; then our preference model. Tested on past elections: re-cut this way, the 2022 state vote picked 35 of 39 winners at the 2022 federal election and the 2018 state vote 32 of 38 in 2019; once the statewide level is set, seats land within about 2 points. Not a forecast: different election, different candidates. VEC count to {TS} Melbourne time.')
json.dump(dict(alt=alt, feed=L['fetched_at']), open('h37.json', 'w')); print(len(alt), dict(w25), dict(w26))
