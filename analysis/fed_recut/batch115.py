"""Batch 115: h77 independents and One Nation in country seats. First preferences counted so far (feed 12:42 UTC 30 Nov, VEC count to 9:25 pm Monday).
Inland country seats: the same 13 used for the Benambra reply (picked before looking at independents); coastal and outer-Melbourne country seats faint.
Lowest One Nation shares: Benambra 26.8, Ovens Valley 28.8, Eildon 30.7 (independent 6.5%), Shepparton 30.9."""
import json, statistics as st
import cards
from cards import card, NAVY, INK, MUTED, LINE, COL
L = json.load(open('/tmp/claude-0/sp/eba/site/data/live/latest.json'))['contests']
INLAND = ['vic-benambra', 'vic-ovens-valley', 'vic-murray-plains', 'vic-mildura', 'vic-gippsland-east', 'vic-gippsland-south', 'vic-shepparton', 'vic-euroa',
          'vic-lowan', 'vic-morwell', 'vic-narracan', 'vic-eildon', 'vic-ripon']
OTHER = ['vic-polwarth', 'vic-south-west-coast', 'vic-macedon', 'vic-bendigo-west', 'vic-bass', 'vic-mornington', 'vic-nepean']
def sh(c):
    t = sum(x['fp_votes'] or 0 for x in L[c]['candidates']); s = lambda p: 100 * sum(x['fp_votes'] or 0 for x in L[c]['candidates'] if x['party'] == p) / t
    ind = max([(100 * (x['fp_votes'] or 0) / t, x['surname']) for x in L[c]['candidates'] if x['party'] in ('IND', 'OTH')] or [(0, '')])
    return s('ONP'), ind
P = {c: sh(c) for c in INLAND + OTHER}
withi = [c for c in INLAND if P[c][1][0] >= 10]; without = [c for c in INLAND if P[c][1][0] < 10]
mw = st.median(P[c][0] for c in withi); mo = st.median(P[c][0] for c in without)
print({c[4:]: (round(P[c][0], 1), round(P[c][1][0], 1)) for c in INLAND}, 'with', [c[4:] for c in withi], round(mw, 1), 'without', round(mo, 1))
assert [c[4:] for c in withi] == ['benambra', 'ovens-valley', 'shepparton']
W, H = 900, 470; X1, Y0, Y1 = 36, 12, 48
fx = lambda v: 70 + v / X1 * (W - 100); fy = lambda v: H - 50 - (v - Y0) / (Y1 - Y0) * (H - 80)
svg = f'<svg viewBox="0 0 {W} {H}" width="100%">'
for y in range(15, 46, 5): svg += f'<line x1="70" y1="{fy(y):.0f}" x2="{W - 30}" y2="{fy(y):.0f}" stroke="#ECE6DA"/><text x="60" y="{fy(y) + 5:.0f}" font-size="14" fill="{MUTED}" text-anchor="end">{y}%</text>'
for x in range(0, 36, 5): svg += f'<text x="{fx(x):.0f}" y="{H - 24}" font-size="14" fill="{MUTED}" text-anchor="middle">{x}%</text>'
svg += f'<text x="{(70 + W - 30) / 2:.0f}" y="{H - 4}" font-size="15" fill="{INK}" text-anchor="middle" font-weight="700">Top independent’s first preferences</text>'
NAME = lambda c: L[c]['name']
OFF = {'vic-benambra': (-14, 26, 'end'), 'vic-ovens-valley': (10, -10, 'start'), 'vic-shepparton': (10, 18, 'start'), 'vic-murray-plains': (10, 5, 'start'), 
       'vic-narracan': (12, 2, 'start'), 'vic-eildon': (10, -8, 'start'), 'vic-gippsland-east': (12, 5, 'start')}
for c in OTHER:
    o, (i, n) = P[c]; svg += f'<circle cx="{fx(i):.1f}" cy="{fy(o):.1f}" r="7" fill="#CFC8BA"/>'
for c in INLAND:
    o, (i, n) = P[c]; strong = c in withi
    svg += f'<circle cx="{fx(i):.1f}" cy="{fy(o):.1f}" r="{11 if strong else 8}" fill="{"#7356A8" if strong else COL["ONP"]}" fill-opacity=".9" stroke="#fff" stroke-width="1.5"/>'
    if c in OFF:
        dx, dy, an = OFF[c]; svg += f'<text x="{fx(i) + dx:.1f}" y="{fy(o) + dy:.1f}" font-size="15" font-weight="{800 if strong else 600}" fill="{NAVY}" text-anchor="{an}">{"Morwell, Mildura, Narracan" if c == "vic-narracan" else NAME(c)}{f" ({n.replace('Mckeeman', 'McKeeman')})" if strong else ""}</text>'
svg += '</svg>'
vis = (f'<div class="card sc"><div class="h3">One Nation first preferences (up) v the top independent (across)<span>inland country seats, counted so far</span></div>{svg}'
       f'<div class="ky"><span><i style="background:#7356A8"></i>strong independent (10%+)</span><span><i style="background:{COL["ONP"]}"></i>other inland seats</span><span><i style="background:#CFC8BA"></i>coastal and outer-Melbourne country seats</span></div></div>'
       f'<div class="row2"><div class="bx"><span>One Nation, seats with a strong independent</span><b>{mw:.1f}%</b><em>median of 3: Benambra, Ovens Valley, Shepparton</em></div>'
       f'<div class="bx"><span>One Nation, other inland seats</span><b>{mo:.1f}%</b><em>median of 10</em></div></div>'
       '<div class="fine">Three seats is a small sample, and this shows a pattern, not a cause: independents may also do best where voters were already looking past the major parties. '
       'Coastal and outer-Melbourne country seats (faint) had lower One Nation votes without independents. VEC count to 9:25 pm Monday.</div>')
CSS = (f'.vis{{margin:10px 0 6px}}.sc{{padding:12px 16px 10px}}.h3{{font-size:17px;font-weight:800;color:{NAVY}}}.h3 span{{font-weight:500;color:{MUTED};font-size:14px;margin-left:8px}}'
       f'.ky{{display:flex;flex-wrap:wrap;gap:6px 16px;font-size:14px;color:{INK};margin-top:4px}}.ky i{{display:inline-block;width:12px;height:12px;border-radius:50%;margin-right:5px}}'
       f'.row2{{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-top:10px}}.bx{{background:#fff;border:1px solid {LINE};border-radius:14px;padding:10px 14px}}'
       f'.bx span{{display:block;font-size:14px;font-weight:700;color:{MUTED}}}.bx b{{font-size:40px;font-weight:800;color:{NAVY};line-height:1.1}}.bx em{{display:block;font-style:normal;font-size:14px;color:{MUTED}}}.fine{{margin-top:8px}}')
card('h77_independents_one_nation', 'Where One Nation fell short', 'Did a strong local independent hold One Nation back?',
     f'In inland country seats, One Nation’s two lowest votes came where a strong independent stood, Benambra and Ovens Valley. Seats with one: a median of <b>{mw:.0f}%</b>, against <b>{mo:.0f}%</b> elsewhere.',
     vis, 'How did your seat go?', foot_a='Find out at', h1=74, css=CSS)
cards.done()
