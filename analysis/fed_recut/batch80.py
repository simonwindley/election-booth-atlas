"""Batch 80: h41 How the federal re-cut works: what it rests on, how it tested, what was tried and left out, what it cannot know.
Numbers from the re-cut pipeline (../fed) and the Atlas analyses; tests from score.py / bias.py on 2022 and 2018-19."""
import json, datetime as dt
import cards
from cards import card, NAVY, INK, MUTED, LINE, COL
A = '/mnt/user-data/uploads/Election Analyser/data/analysis/'
M = json.load(open(A + 'member_effects.json')); O = json.load(open(A + 'open_seat_penalty.json')); X = json.load(open(A + 'cross_level.json'))['split_tickets']
FD = '/tmp/claude-0/sp/fed/'; R = json.load(open(FD + 'fed_fp_local.json'))['divisions']
bv = sum(v['booth_votes'] for v in R.values()); sv = sum(v['shared_votes'] for v in R.values())
xi = X['ALP']['pooled']['ind_fed']['pts'] + X['COAL']['pooled']['ind_fed']['pts']
L = json.load(open('/tmp/claude-0/sp/eba/site/data/live/latest.json'))
TS = (dt.datetime.fromisoformat(L['fetched_at']) + dt.timedelta(hours=11)).strftime('%-I:%M %p').lower()
steps = [('Booths', f'Each election-day booth goes to the federal division it sits in ({100 * bv / (bv + sv):.0f}% of votes so far).'),
         ('Other votes', 'Early, postal and absent votes are shared by where each district\'s voters live (2021 Census), each piece keeping its own booths\' lean.'),
         ('Independents', f'Sitting federal independents (Indi, Kooyong) get the personal vote we measure at polling places used at both levels, about {xi:.0f} points.'),
         ('Preferences', 'Our 2026 model, which lands within 1.2 points of the VEC\'s real two-candidate counts across all 88 seats.')]
st = ''.join(f'<div class="st"><b>{i + 1}</b><div><em>{h}</em> {t}</div></div>' for i, (h, t) in enumerate(steps))
tests = (f'<table class="tb"><tr><th></th><th>Winners right</th><th>Average miss per seat, once the statewide level is set</th></tr>'
         f'<tr><td>2022 state → 2022 federal</td><td><b>35 of 39</b></td><td>1.9 points</td></tr>'
         f'<tr><td>2018 state → 2019 federal</td><td><b>32 of 38</b></td><td>1.8 points</td></tr></table>'
         f'<div class="nt">The map holds up. The level moves with the federal mood: in 2018 state Labor ran 4.4 points ahead of federal Labor six months later.</div>')
left = (f'<div class="kk"><b>Personal votes.</b> Real on average: a first-term MP who won the seat gains {M["all"]["sophomore_gain"]["pts"]:.1f} points, a retiring MP costs {abs(O["all"]["fp_party"]["open_minus_veteran"]):.1f}, a sitting state MP lifts the state vote {X["ALP"]["pooled"]["xs"]["pts"]:.1f}–{X["COAL"]["pooled"]["xs"]["pts"]:.1f}. Applied seat by seat they made both tests worse, so they are left out.</div>'
        f'<div class="kk"><b>Ballot order.</b> No federal ballot yet, so none applied.</div>')
cant = ('<div class="kk"><b>Candidates not yet chosen.</b> The 2022 teal wins in Kooyong and Goldstein were not in any state vote.</div>'
        '<div class="kk"><b>The federal mood</b>, and whether One Nation\'s state vote would hold at a federal election (see the scenarios).</div>')
vis = (f'<div class="row2"><div class="pn"><div class="ct">What it rests on</div>{st}</div>'
       f'<div class="col"><div class="pn"><div class="ct">How it tested<span>past state votes, re-cut the same way, against the federal election nearest in time</span></div>{tests}</div></div></div>'
       f'<div class="row2"><div class="pn k"><div class="ct">Tried and left out</div>{left}</div><div class="pn k"><div class="ct">What it cannot know</div>{cant}</div></div>'
       f'<div class="fine">VEC count to {TS} Melbourne time; 2024 federal divisions. Tests: 2022 state onto 2021 federal lines, 2018 state onto 2018 federal lines, scored against the AEC\'s results; average miss over Labor v Coalition seats. Election Booth Atlas analyses, Victorian elections 1999–2025.</div>')
CSS = (f'.vis{{margin:12px 0 8px;justify-content:flex-start;gap:12px}}.row2{{display:flex;gap:12px}}.col{{flex:1;display:flex;flex-direction:column}}.pn{{flex:1;background:#fff;border:1px solid {LINE};border-radius:18px;padding:13px 17px 12px}}'
       f'.ct{{font-size:18px;font-weight:800;color:{NAVY};margin-bottom:8px}}.ct span{{display:block;font-weight:500;color:{MUTED};font-size:13px}}'
       f'.st{{display:flex;gap:10px;margin-top:11px;font-size:15.5px;line-height:1.38;color:{INK}}}.st b{{flex:0 0 26px;height:26px;border-radius:50%;background:{NAVY};color:#fff;display:flex;align-items:center;justify-content:center;font-size:14px}}.st em{{font-style:normal;font-weight:800;color:{NAVY}}}'
       f'.tb{{width:100%;border-collapse:collapse;font-size:16px;color:{INK}}}.tb th{{text-align:left;font-size:12.5px;color:{MUTED};font-weight:700;padding:4px 6px;border-bottom:1px solid {LINE}}}.tb td{{padding:9px 6px;border-bottom:1px solid {LINE}}}.tb b{{color:{NAVY};font-size:18px;white-space:nowrap}}'
       f'.nt{{font-size:15.5px;line-height:1.4;color:{INK};margin-top:10px}}.pn.k .kk{{font-size:15.5px;line-height:1.4;color:{INK};margin-top:6px}}.kk b{{color:{NAVY}}}')
card('h41_recut_method', 'How the re-cut works', 'What does it rest on?',
     'Real 2026 state votes, moved onto federal lines, then tested against two past federal elections. It shows where the state vote sits. It is not a federal forecast.',
     vis, 'Every booth, every seat.', foot_a='Live at', h1=74, css=CSS)
cards.done()
alt = ('Election Booth Atlas card titled "How the re-cut works": what does it rest on? Real 2026 state votes, moved onto federal lines, then tested against two past federal elections; it shows where the state vote sits and is not a federal forecast. '
       'What it rests on: ' + ' '.join(f'{i + 1}. {h}: {t}' for i, (h, t) in enumerate(steps)) +
       ' How it tested: the 2022 state vote re-cut onto federal lines picked 35 of 39 winners at the 2022 federal election, an average miss of 1.9 points per seat once the statewide level is set; the 2018 state vote picked 32 of 38 in 2019, 1.8 points once the level is set. The map holds up; the level moves with the federal mood (in 2018 state Labor ran 4.4 points ahead of federal Labor six months later). '
       f'Tried and left out: personal votes, real on average (a first-term MP who won the seat gains {M["all"]["sophomore_gain"]["pts"]:.1f} points, a retiring MP costs {abs(O["all"]["fp_party"]["open_minus_veteran"]):.1f}, a sitting state MP lifts the state vote {X["ALP"]["pooled"]["xs"]["pts"]:.1f} to {X["COAL"]["pooled"]["xs"]["pts"]:.1f}), made both tests worse seat by seat; ballot order, as there is no federal ballot yet. '
       'What it cannot know: candidates not yet chosen (the 2022 teal wins in Kooyong and Goldstein were not in any state vote), the federal mood, and whether One Nation\'s state vote would hold at a federal election.')
json.dump(dict(alt=alt), open('h41.json', 'w')); print(len(alt))
