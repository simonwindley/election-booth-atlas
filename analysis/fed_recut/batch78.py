"""Batch 78: h39 What moves a seat beyond the swing. Candidate effects measured on Victorian state and federal results, 1999-2025,
from the Atlas's own analyses (data/analysis/member_effects, open_seat_penalty, returning_challengers, cross_level, hometown_effect; site/data/ballot_effects)."""
import json
import cards
from cards import card, NAVY, INK, MUTED, LINE, COL
A = '/mnt/user-data/uploads/Election Analyser/data/analysis/'
M = json.load(open(A + 'member_effects.json')); O = json.load(open(A + 'open_seat_penalty.json')); R = json.load(open(A + 'returning_challengers.json'))
X = json.load(open(A + 'cross_level.json')); H = json.load(open(A + 'hometown_effect.json')); B = json.load(open('/mnt/user-data/uploads/Election Analyser/site/data/ballot_effects.json'))
SG = json.load(open(A + 'state_government_at_federal.json'))
def find(o, key):
    if isinstance(o, dict):
        if key in o: return o[key]
        for v in o.values():
            r = find(v, key)
            if r is not None: return r
    return None
rc = find(R, 'v_first_term_member_who_won_it')
op = O['all']['fp_party']
ROWS = [  # (group, label, pts, lo, hi, colour)
    ('Personal vote, same seat', 'First-term MP who won the seat from the other side', M['all']['sophomore_gain']['pts'], M['all']['sophomore_gain']['lo'], M['all']['sophomore_gain']['hi'], 'var'),
    ('Personal vote, same seat', 'First-term MP who took over a colleague\'s seat', M['all']['sophomore_held']['pts'], M['all']['sophomore_held']['lo'], M['all']['sophomore_held']['hi'], 'var'),
    ('Personal vote, same seat', 'MP retires; the party runs someone new', op['open_minus_veteran'], op['lo'], op['hi'], 'var'),
    ('Same polling place, state v federal vote', 'Sitting Coalition state MP', X['split_tickets']['COAL']['pooled']['xs']['pts'], X['split_tickets']['COAL']['pooled']['xs']['lo'], X['split_tickets']['COAL']['pooled']['xs']['hi'], 'var'),
    ('Same polling place, state v federal vote', 'Sitting Labor state MP', X['split_tickets']['ALP']['pooled']['xs']['pts'], X['split_tickets']['ALP']['pooled']['xs']['lo'], X['split_tickets']['ALP']['pooled']['xs']['hi'], 'var'),
]
for r in ROWS: print(r[1], round(r[2], 2), round(r[3], 2), round(r[4], 2))
N = M['all']['n']; HT = H['headline']['kept_at_20km_vs_1km']; BM = B['model']
W, L0, R0 = 500, 225, 14; X0, X1 = -4, 6
fx = lambda v: L0 + (W - L0 - R0) * (v - X0) / (X1 - X0)
y = 26; svg = ''; last = None
svg += ''.join(f'<line x1="{fx(t):.1f}" x2="{fx(t):.1f}" y1="14" y2="{14 + 9 * 52:.0f}" stroke="{"#CFC8BA" if t == 0 else "#EEE9DF"}" stroke-width="{1.5 if t == 0 else 1}"/>' for t in range(-4, 7, 2))
for g, lab, p, lo, hi, _ in ROWS:
    if g != last:
        y += 14 if last else 0
        svg += f'<text x="0" y="{y:.0f}" font-size="13" font-weight="800" fill="{MUTED}" letter-spacing=".03em">{g.upper()}</text>'; y += 24; last = g
    c = COL['ALP'] if 'Labor' in lab else COL['COAL'] if 'Coalition' in lab else (NAVY if p > 0 else '#B04A3A')
    words = lab.split(); l1, l2 = '', ''
    for w_ in words:
        if len(l1 + ' ' + w_) <= 30 and not l2: l1 = (l1 + ' ' + w_).strip()
        else: l2 = (l2 + ' ' + w_).strip()
    svg += f'<text x="0" y="{y + (0 if l2 else 5):.0f}" font-size="14.5" font-weight="700" fill="{INK}">{l1}</text>' + (f'<text x="0" y="{y + 17:.0f}" font-size="14.5" font-weight="700" fill="{INK}">{l2}</text>' if l2 else '')
    yy = y + (6 if l2 else 0)
    svg += f'<line x1="{fx(lo):.1f}" x2="{fx(hi):.1f}" y1="{yy}" y2="{yy}" stroke="{c}" stroke-width="3" stroke-opacity=".45" stroke-linecap="round"/><circle cx="{fx(p):.1f}" cy="{yy}" r="7" fill="{c}"/>'
    svg += f'<text x="{fx(hi) + 10 if p > 0 else fx(lo) - 10:.1f}" y="{yy + 5}" font-size="15" font-weight="800" fill="{c}" text-anchor="{"start" if p > 0 else "end"}">{p:+.1f}</text>'
    y += 54
H_ = y + 4
svg += ''.join(f'<text x="{fx(t):.1f}" y="{H_ + 14:.0f}" font-size="12.5" fill="{MUTED}" text-anchor="middle">{t:+d}</text>'.replace('+0<', '0<') for t in range(-4, 7, 2))
svg += f'<text x="{fx(0.5):.1f}" y="{H_ + 32:.0f}" font-size="12.5" fill="{MUTED}" text-anchor="middle">points of first preferences; bar = 95% range</text>'
sv = f'<svg viewBox="0 0 {W} {H_ + 40:.0f}" width="100%">{svg}</svg>'
side = (f'<div class="kk"><b>Donkey vote.</b> When a candidate is knocked out, about {100 * BM["below"]:.1f}% of their pile goes to the candidate just below them on the ballot and {100 * BM["above"]:.1f}% to the one just above, beyond any party preference. <i>In our state model; the federal re-cut needs a ballot first.</i></div>'
        f'<div class="kk"><b>Friends and neighbours.</b> 20 km from their best booth, an independent keeps about {100 * HT["independents, all"]:.0f}% of their vote share; Labor and the Coalition about {100 * HT["ALP, all"]:.0f}%.</div>'
        f'<div class="kk"><b>Retirements feed minors.</b> The {abs(op["open_minus_veteran"]):.1f} points a party loses when its MP retires go almost entirely to Greens, independents and minor parties, not the other major party.</div>'
        f'<div class="kk"><b>No federal payback.</b> Federal swings in a state show no sign of punishing whichever party runs that state. The reverse is murkier: in six state elections where the federal government\'s party was in state opposition, it lost 3 points on average, from -11 to +4.</div>')
vis = (f'<div class="row2"><div class="pn ch"><div class="ct">The personal vote<span>first three: v a long-serving MP standing again (same party, same election); last two: state v federal vote at the same polling place</span></div>{sv}</div>'
       f'<div class="pn k"><div class="ct">And other effects</div>{side}</div></div>'
       f'<div class="fine">Victorian state elections 1999–2022 and federal elections in Victoria 2004–2025: {N} seats where the member\'s party stood again, plus every polling place used at both a state and a nearby federal election. '
       f'Seat changes compared with the same party\'s other seats at the same election, so the statewide swing cancels; ranges by bootstrap. Election Booth Atlas analyses.</div>')
CSS = (f'.vis{{margin:12px 0 8px;justify-content:flex-start}}.row2{{display:flex;gap:12px}}.pn{{background:#fff;border:1px solid {LINE};border-radius:18px;padding:12px 16px 10px}}.pn.ch{{flex:1.45}}'
       f'.ct{{font-size:18px;font-weight:800;color:{NAVY};margin-bottom:8px}}.ct span{{display:block;font-weight:500;color:{MUTED};font-size:13px}}'
       f'.pn.k{{flex:1;display:flex;flex-direction:column;gap:12px}}.kk{{font-size:15px;line-height:1.42;color:{INK}}}.kk b{{color:{NAVY}}}.kk i{{color:{MUTED}}}')
card('h39_candidate_effects', 'What moves a seat beyond the swing', 'Do candidates matter?',
     f'Yes, by a few points. Across 25 years of Victorian results, an MP who has just won a seat gains about <b>{M["all"]["sophomore_gain"]["pts"]:.1f} points</b> at their first re-election, and a party loses about <b>{abs(op["open_minus_veteran"]):.1f}</b> when its MP retires.',
     vis, 'Every booth, every seat.', foot_a='Live at', h1=70, css=CSS)
cards.done()
alt = (f'Election Booth Atlas card titled "What moves a seat beyond the swing": do candidates matter? Yes, by a few points. Effects on a party\'s first-preference vote, measured against a long-serving MP standing again (same party, same election), Victorian state and federal elections 1999 to 2025, {N} seats: '
       + '; '.join(f'{lab} {p:+.1f} points (95% range {lo:+.1f} to {hi:+.1f})' for g, lab, p, lo, hi, _ in ROWS[:3])
       + f'. At polling places used for both a state and a nearby federal election, a sitting state MP lifts their party\'s state vote above its federal vote: Coalition {ROWS[3][2]:+.1f}, Labor {ROWS[4][2]:+.1f}. '
       f'Also: when a candidate is knocked out, about {100 * BM["below"]:.1f}% of their pile goes to the candidate just below on the ballot and {100 * BM["above"]:.1f}% to the one above (already in our model); 20 km from their best booth an independent keeps about {100 * HT["independents, all"]:.0f}% of their vote share, Labor and the Coalition about {100 * HT["ALP, all"]:.0f}%; retirements feed Greens, independents and minor parties; federal swings show no sign of punishing the party running the state; the reverse is murkier (in six state elections where the federal government\'s party was in state opposition, it lost 3 points on average, from -11 to +4).')
json.dump(dict(alt=alt), open('h39.json', 'w')); print(len(alt))
