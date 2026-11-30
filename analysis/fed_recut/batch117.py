"""Batch 117: h79 Benambra, booth by booth (local reply card). VEC two-candidate count McKeeman v Martin by booth and vote type (feed 12:42 UTC 30 Nov,
VEC count to 9:25 pm Monday); still to come and projection from seatpack.json (seatpack.mjs)."""
import json, gzip, re, math
import cards
from cards import card, seatmap, NAVY, INK, MUTED, LINE, COL
nk = lambda s: re.sub(r'[^a-z0-9]', '', (s or '').lower())
B = json.load(gzip.open('/tmp/claude-0/sp/eba/site/data/booths.json.gz')); i = B['cols']; c22 = {}
for r in B['rows']:
    d = dict(zip(i, r))
    if d['election_id'] == 'vic2022' and d['lat']: c22[(d['contest_id'], nk(d['booth_name']))] = (d['lat'], d['lon'])
GEO = json.load(open('/tmp/claude-0/sp/eba/site/data/booth_geo_2026.json'))['booths']
cid = 'vic-benambra'; c = json.load(open('/tmp/claude-0/sp/eba/site/data/live/latest.json'))['contests'][cid]
S = json.load(open('/tmp/claude-0/sp/seatpack.json'))[cid]
K = {x['candidate_id']: x for x in c['candidates']}; M = next(k for k in K if K[k]['surname'] == 'Mckeeman'); T = next(k for k in K if K[k]['surname'] == 'Martin')
IC, LC = '#6C4BA6', COL['LIB']
tt = {x['candidate_id']: x['votes'] for x in c['tcp_total']}; T2 = tt[M] + tt[T]
agg = {}; dots = []; nM = nT = 0
for b in c['booths'].values():
    t = b.get('tcp') or {}
    if not t: continue
    a = agg.setdefault(b['type'], [0, 0]); a[0] += t.get(M, 0); a[1] += t.get(T, 0)
    if b['type'] != 'ordinary': continue
    s = t.get(M, 0) + t.get(T, 0); ll = GEO.get(b['booth_id']) or c22.get((cid, nk(b['name'])))
    if s < 50 or not ll: continue
    m = 100 * t.get(M, 0) / s; win = m >= 50; nM += win; nT += not win
    op = min(1, 0.35 + abs(m - 50) / 25)
    dots.append((ll[1], ll[0], IC if win else LC, 4 + 3.2 * math.sqrt(s / 1000), op, b['name'], m))
assert tt[M] == 19440 and tt[T] == 19574
svgdots = [(d[0], d[1], d[2], d[3]) for d in dots]
labs = []
for nm, dx, dy in (('Beechworth', -12, 22), ('Wooragee', -12, -16), ('Corryong', -10, -14), ('Tallangatta', 12, 26)):
    d = next((x for x in dots if x[5] == nm), None)
    if d: labs.append((d[0], d[1], f'{nm} {d[6]:.0f}%', dx, dy))
mp = seatmap('vic_la_2022', cid, svgdots, labs, W=952, H=360, pad=16)
rows = ''
for k, l in [('ordinary', 'Election-day booths'), ('early', 'Early votes'), ('postal', 'Postal votes')]:
    a, b2 = agg[k]; s = 100 * a / (a + b2)
    rows += (f'<div class="vr"><div class="vl">{l}<span>{a + b2:,} counted</span></div><div class="vb"><i style="width:{s:.1f}%;background:{IC}"></i><i style="flex:1;background:{LC}"></i><u></u></div>'
             f'<div class="vn">{s:.0f}% McKeeman</div></div>')
pr = {x['id']: x for x in S['pair']}; come = S['expected'] - S['counted']
s0 = 100 * tt[M] / T2
vis = (f'<div class="card mp">{mp}<div class="k"><span><i style="background:{IC}"></i>McKeeman ahead ({nM})</span><span><i style="background:{LC}"></i>Martin ahead ({nT})</span><em>election-day booths; labels show McKeeman’s two-candidate share</em></div></div>'
       f'<div class="bx"><div class="h">The VEC’s count so far · {T2:,} votes</div>'
       f'<div class="pb"><i style="width:{s0:.2f}%;background:{IC}"></i><i style="flex:1;background:{LC}"></i><u></u></div>'
       f'<div class="pl"><span>McKeeman (Independent) <b>{tt[M]:,}</b></span><span><b>{tt[T]:,}</b> Martin (Liberal)</span></div>{rows}</div>'
       f'<div class="two"><div class="bx"><div class="h">Still to come</div><div class="big2">~{round(come, -3):,.0f}</div><div class="sub">votes, our estimate; early and postal votes so far lean Martin</div></div>'
       f'<div class="bx pj"><div class="h">Our projection</div><div class="pp"><b style="color:{LC}">{100 * pr[T]["share"]:.1f}</b><span>Martin</span><b style="color:{IC}">{100 * pr[M]["share"]:.1f}</b><span>McKeeman</span></div><div class="tag">in doubt</div></div></div>'
       '<div class="fine">VEC count to 9:25 pm Monday. Map: election-day booths with 50+ two-candidate votes. Still to come: the Atlas model’s projected total less the votes counted. Estimates, not results.</div>')
CSS = (f'.vis{{margin:8px 0 0;display:block}}.mp{{padding:6px 10px 8px}}.k{{display:flex;flex-wrap:wrap;gap:6px 16px;font-size:14.5px;color:{INK};justify-content:center;margin-top:4px}}.k i{{display:inline-block;width:12px;height:12px;border-radius:50%;margin-right:5px}}.k em{{font-style:normal;color:{MUTED}}}'
       f'.bx{{background:#fff;border:1px solid {LINE};border-radius:14px;padding:10px 18px;margin-top:10px}}.h{{font-size:13.5px;font-weight:800;color:{MUTED};text-transform:uppercase;letter-spacing:.04em;margin-bottom:6px}}'
       f'.pb{{display:flex;height:26px;border-radius:6px;overflow:hidden;position:relative}}.pb u,.vb u{{position:absolute;left:50%;top:-4px;bottom:-4px;border-left:2px dashed {NAVY}}}'
       f'.pl{{display:flex;justify-content:space-between;font-size:17px;margin:5px 0 2px;color:{INK}}}.pl b{{color:{NAVY}}}'
       f'.vr{{display:grid;grid-template-columns:190px 1fr 150px;gap:12px;align-items:center;margin:4px 0}}.vl{{font-size:16px;font-weight:700;color:{INK}}}.vl span{{display:block;font-size:12.5px;color:{MUTED};font-weight:500}}'
       f'.vb{{display:flex;height:16px;border-radius:4px;overflow:hidden;position:relative}}.vn{{font-size:16px;font-weight:800;text-align:right;color:{NAVY}}}'
       f'.two{{display:grid;grid-template-columns:1fr 1fr;gap:10px}}.big2{{font-size:40px;font-weight:800;color:{NAVY}}}.sub{{font-size:13.5px;color:{MUTED}}}'
       f'.pj{{text-align:center}}.pp{{display:grid;grid-template-columns:auto auto;gap:0 10px;justify-content:center;align-items:baseline}}.pp b{{font-size:38px;font-weight:800}}.pp span{{font-size:16px;font-weight:700;color:{INK};text-align:left}}'
       f'.tag{{margin-top:4px;display:inline-block;font-size:13px;font-weight:700;color:{MUTED};border:1px dashed {MUTED};border-radius:20px;padding:2px 12px}}.fine{{font-size:13px;color:{MUTED};margin-top:8px}}')
card('h79_benambra', 'Benambra', 'Who’s ahead?',
     f'On the VEC’s count, <b>Martin leads by {tt[T] - tt[M]} votes</b>. McKeeman wins the election-day booths, but early and postal votes lean Martin, and about {round(come, -3):,.0f} are still to come.',
     vis, 'Every booth, every count.', foot_a='Live at', h1=84, css=CSS + '.a{font-size:24px}')
cards.done()
print(nM, nT, {k: (v[0], v[1], round(100 * v[0] / sum(v), 1)) for k, v in agg.items()}, round(come))
