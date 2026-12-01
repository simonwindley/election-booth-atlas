"""Batch 119: h81 still to count (replaces h73 as the morning post, 1 Dec 2026). Votes still to count: the Atlas projection's pools after the
1 Dec fixes (expected ballots = 2026 roll x 2022 turnout; early votes still to come = VEC early ballots cast less those counted; postal, absent,
provisional scaled to fit), feed 23:47 UTC 30 Nov (left_2347.json from left.mjs on index_fixdbg.html). Close seats: projected lead in votes =
(2 x share - 1) x expected formal. History strip: as batch111 (pooled Labor v Coalition seats), 2026 recomputed on the same feed."""
import json, collections
import cards
from cards import card, NAVY, INK, MUTED, LINE, COL, TEAL
R = json.load(open('/tmp/claude-0/sp/left_2347.json'))
L = json.load(open('/tmp/claude-0/sp/latest_2347.json'))['contests']
# votes still to count, by type
T = collections.Counter(); counted = 0; expected = 0
for v in R.values():
    counted += v['counted']; expected += v['expected']
    for q in v['pools']:
        if q.get('n') is not None: T[q['t']] += q['n'] - q['c']
left = expected - counted
assert abs(left - sum(T.values())) < 2000, (left, T)
# close seats
PN = {'LIB': 'Lib', 'NAT': 'Nat', 'ALP': 'Lab', 'GRN': 'Grn', 'IND': 'Ind', 'ONP': 'ON'}
rows = []
for cid, v in R.items():
    if not v['proj']: continue
    s = v['proj'][0][2]; E = v['expected']; lead = (2 * s - 1) * E; lft = E - v['counted']
    if lead < 1000: rows.append(dict(name=v['name'], a=v['proj'][0], b=v['proj'][1], lead=lead, left=lft))
rows.sort(key=lambda r: r['lead'] / r['left'])
assert [r['name'] for r in rows] == ['Albert Park', 'Essendon', 'Monbulk', 'Narre Warren South', 'Prahran', 'Ivanhoe', 'Benambra'], [r['name'] for r in rows]
# history (batch111 method, 2026 on this feed)
g = lambda p: 'COAL' if p in ('LIB', 'NAT') else p
agg = collections.defaultdict(collections.Counter); seats = 0
for cid, c in L.items():
    P = {x['candidate_id']: g(x['party']) for x in c['candidates']}
    if sorted(P.get(x) for x in (c.get('tcp_pair') or [])) != ['ALP', 'COAL']: continue
    seats += 1
    for b in c['booths'].values():
        ty = {'ordinary': 'day', 'early': 'early', 'postal': 'postal'}.get(b['type'])
        if ty and b.get('tcp'):
            for k, x in b['tcp'].items(): agg[ty][P[k]] += x
alp = {k: 100 * x['ALP'] / sum(x.values()) for k, x in agg.items()}
YRS = [('2006', 55.4, 51.0, 47.3), ('2010', 48.3, 45.4, 43.6), ('2014', 52.2, 50.0, 44.7), ('2018', 58.1, 54.3, 49.7), ('2022', 55.0, 53.8, 51.9), ('2026', alp['day'], alp['early'], alp['postal'])]
k = lambda n: f'{1000 * round(n / 1000):,}'
r10 = lambda n: f'{10 * round(n / 10):,}'
# 1. the bar of what's left
segs = [('early', 'Early votes', '#7FA3C9', 'VEC: cast, not yet counted'), ('postal', 'Postal votes', '#2F5D8C', 'more arrive until Friday'), ('absent', 'Absent votes', '#B9B2A4', 'counted this week')]
other = left - sum(T[s[0]] for s in segs)
tot3 = sum(T[t] for t, *_ in segs)   # the bar shows the three main pools (provisional and other votes, ~10,000, left out)
bar = ''.join(f'<i style="width:{100 * T[t] / tot3:.2f}%;background:{c}"></i>' for t, _, c, _ in segs)
lab = ''.join(f'<div class="lg" style="width:{100 * T[t] / tot3:.2f}%"><b style="color:{c if t != "absent" else "#8A8272"}">{k(T[t])}</b><span>{n}</span><em>{note}</em></div>' for t, n, c, note in segs)
part1 = (f'<div class="card p1"><div class="h3">Still to count<span>about {k(left)} formal votes, {100 * left / expected:.0f}% of the expected total</span></div>'
         f'<div class="sb">{bar}</div><div class="lgs">{lab}</div></div>')
# 2. close seats: lead vs votes still to count
mx = max(r['left'] for r in rows)
seatrows = ''
for r in rows:
    a, b = r['a'], r['b']
    nm = lambda x: {'Mckeeman': 'McKeeman'}.get(x, x)
    seatrows += (f'<div class="sr"><div class="sn"><b>{r["name"]}</b><span><i style="color:{COL[a[0]]}">{nm(a[1])} ({PN[a[0]]})</i> v {nm(b[1])} ({PN[b[0]]})</span></div>'
                 f'<div class="track"><div class="lft" style="width:{100 * r["left"] / mx:.1f}%"><i style="width:{100 * r["lead"] / r["left"]:.1f}%;background:{COL[a[0]]}"></i></div></div>'
                 f'<div class="nums"><b style="color:{COL[a[0]]}">~{r10(r["lead"])}</b><span>{100 * round(r["left"] / 100):,}</span></div></div>')
part2 = (f'<div class="card p2"><div class="h3">Seven seats with a lead under 1,000 votes<span>projected lead (colour) v votes still to count (grey)</span></div>'
         f'<div class="hd"><span></span><span></span><span><b>lead</b> · to count</span></div>{seatrows}</div>')
# 3. history strip
mxh = 12; cols = ''
for y, d, e, p in YRS:
    ge, gp = d - e, d - p; now = y == '2026'
    cols += (f'<div class="yc{" now" if now else ""}"><div class="bars"><div class="b"><em>{ge:.1f}</em><i class="e" style="height:{100 * ge / mxh:.0f}%"></i></div>'
             f'<div class="b"><em>{gp:.1f}</em><i class="p" style="height:{100 * gp / mxh:.0f}%"></i></div></div><span>{y}{"*" if now else ""}</span></div>')
part3 = (f'<div class="card p3"><div class="hx"><div class="h3s">Early and postal votes lean Coalition, more than ever</div>'
         f'<div class="ky"><span><i class="e"></i>Early</span><span><i class="p"></i>Postal</span></div><div class="sub">points more Coalition than election-day votes, Labor v Coalition seats</div></div><div class="ycs">{cols}</div></div>')
fine = ('<div class="fine">Atlas projection, VEC count to 10:47 am Tuesday. Early votes left: VEC early-voting figures; others from this year’s roll and 2022 turnout. '
        f'Essendon, Monbulk: VEC counting Liberal v Labor. * 2026: count so far, {seats} Labor v Coalition seats.</div>')
vis = part1 + part2 + part3 + fine
CSS = (f'.vis{{margin:10px 0 4px}}.card{{padding:12px 20px}}.h3{{font-size:19px;font-weight:800;color:{NAVY}}}.h3 span{{font-weight:500;color:{MUTED};font-size:14.5px;margin-left:8px}}'
       f'.sb{{display:flex;height:30px;border-radius:8px;overflow:hidden;margin:8px 0 6px}}.sb i{{display:block;height:100%}}'
       f'.lgs{{display:flex}}.lg{{text-align:center;white-space:nowrap}}.lg b{{display:block;font-size:30px;font-weight:800;line-height:1.05}}.lg span{{display:block;font-size:15px;font-weight:700;color:{INK}}}.lg em{{display:block;font-style:normal;font-size:13px;color:{MUTED}}}'
       f'.p2{{margin-top:10px}}.hd{{display:grid;grid-template-columns:300px 1fr 130px;font-size:13px;color:{MUTED};text-align:right;margin-top:2px}}'
       f'.sr{{display:grid;grid-template-columns:300px 1fr 130px;align-items:center;gap:10px;padding:3px 0;border-top:1px solid {LINE}}}.sr:nth-child(3){{border-top:0}}'
       f'.sn b{{display:block;font-size:18px;color:{NAVY}}}.sn span{{font-size:13.5px;color:{MUTED}}}.sn i{{font-style:normal;font-weight:700}}'
       f'.track{{height:20px}}.lft{{height:100%;background:#E4DED2;border-radius:4px;overflow:hidden}}.lft i{{display:block;height:100%;min-width:3px}}'
       f'.nums{{text-align:right;font-size:15px;color:{MUTED}}}.nums b{{font-size:19px;margin-right:8px}}'
       f'.p3{{margin-top:10px;padding:10px 20px 8px}}.hx{{display:flex;flex-wrap:wrap;align-items:baseline;gap:4px 14px}}.h3s{{font-size:17px;font-weight:800;color:{NAVY}}}.sub{{width:100%;font-size:13px;color:{MUTED}}}'
       f'.ky{{display:flex;gap:12px;font-size:13.5px;color:{INK}}}.ky i{{display:inline-block;width:12px;height:10px;border-radius:2px;margin-right:5px}}'
       f'.ycs{{display:grid;grid-template-columns:repeat(6,1fr);gap:12px;height:105px;margin-top:4px}}.yc{{display:flex;flex-direction:column;align-items:center}}.bars{{flex:1;display:flex;gap:4px;align-items:flex-end;width:100%}}'
       f'.b{{flex:1;height:100%;display:flex;flex-direction:column;justify-content:flex-end;align-items:center}}.b em{{font-style:normal;font-size:12.5px;font-weight:700;color:{NAVY};margin-bottom:2px}}'
       f'.b i{{display:block;width:100%;border-radius:3px 3px 0 0}}i.e{{background:#7FA3C9}}i.p{{background:#2F5D8C}}.yc span{{font-size:14px;font-weight:800;color:{NAVY};margin-top:3px}}'
       f'.yc.now span,.yc.now .b em{{color:#C0392B}}.fine{{margin-top:8px}}')
card('h81_still_to_count', '1 in 6 votes still to count', 'Do they matter?',
     'In seven seats: leads of a few hundred votes, thousands still to count.', vis, 'How did your booth vote?', foot_a='Find out at', h1=76, css=CSS)
cards.done()
print('left', left, dict(T), 'share', round(left / expected, 3), 'gaps', round(alp['day'] - alp['early'], 1), round(alp['day'] - alp['postal'], 1), 'seats', seats)
for r in rows: print(r['name'], round(r['lead']), round(r['left']))
