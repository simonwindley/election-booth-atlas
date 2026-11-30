"""Batch 114: h76 Bendigo West refresh of g01b (the multicoloured booths) with all booths in (VEC count to 9:25 pm Monday, feed 12:42 UTC 30 Nov)
and the Atlas model's exclusion path (vid/lad_vic-bendigo-west.json from lad5.mjs)."""
import json, math
src = open('batch38.py').read().split("R = {}")[0].replace("/mnt/user-data/uploads/Election Analyser/site/data/live/latest.json", "/tmp/claude-0/sp/eba/site/data/live/latest.json")
exec(src)
TS = '9:25 pm Monday'
r = json.load(open('/tmp/claude-0/sp/vid/lad_vic-bendigo-west.json')); C = {f['id']: (f['name'], f['party'], f['votes']) for f in r['fp']}; T = r['formal']
tot = {k: C[k][2] for k in C}; steps = []
for s in r['ladder']:
    alive = sorted([(v, k) for k, v in tot.items() if v > 0], reverse=True)
    top = sorted((s['to'] or {}).items(), key=lambda kv: -kv[1])[:1]
    steps.append((C[s['id']], 100 * s['votes'] / T, [(C[k], 100 * v / T) for v, k in alive], (C[top[0][0]][0], 100 * top[0][1] / s['votes']) if top else None))
    tot[s['id']] = 0
    for k, v in (s['to'] or {}).items(): tot[k] = tot.get(k, 0) + v
pair = [(C[x['id']], 100 * x['share']) for x in r['pair']]
assert [p[0][0] for p in pair] == ['Hutchings', 'Shaw'] and round(pair[0][1], 1) == 56.0
c, bs, miss = seat('vic-bendigo-west'); by = {b['name']: b for b in bs}
dots = []
for b in bs:
    if not b['ll']: continue
    lat, lon = b['ll']
    if b['rep']: dots.append((lon, lat, col(b['sh'][0][1]), 3.5 + 1.1 * math.sqrt(b['t'] / 100)))
feat = ['Chewton', 'Lockwood', 'Harcourt', 'Maldon']
offs = {'Chewton': (12, 20), 'Lockwood': (-12, -10), 'Maldon': (-12, -10)}
labels = [(by[n]['ll'][1], by[n]['ll'][0], f'{n}', *offs.get(n, (12, -10))) for n in feat]
m = seatmap('vic_la_2022', 'vic-bendigo-west', dots, labels, W=952, H=330, pad=16)
lead = {}
for b in bs:
    if b['rep']: lead[b['sh'][0][1]] = lead.get(b['sh'][0][1], 0) + 1
key = ''.join(f'<span><i style="background:{col(p)}"></i>{PN.get(p, p)} {n}</span>' for p, n in sorted(lead.items(), key=lambda x: -x[1]))
pan = ''.join(f'<div class="p" style="border-top:6px solid {col(by[n]["sh"][0][1])}"><b>{n}</b><span>' + ' · '.join(f'{PN.get(p, p)} {v:.0f}' for v, p in by[n]['sh'][:2]) + '</span></div>' for n in feat)
# ladder: first preferences of the top four, then the last two exclusions
fp4 = sorted(((C[k], 100 * C[k][2] / T) for k in C), key=lambda x: -x[1])[:4]
def chips(rows): return ''.join(f'<div class="ch" style="border-left:6px solid {col(cp[1])}"><b>{cp[0]}</b><span>{PN.get(cp[1], cp[1])}</span><em>{v:.1f}</em></div>' for cp, v in rows)
lab_out = steps[-2]; on_out = steps[-1]
lad = (f'<div class="st"><div class="sl">First preferences</div><div class="cs">{chips(fp4)}</div></div>'
       f'<div class="st"><div class="sl">After Animal Justice, Socialists and Family First</div><div class="cs">{chips(lab_out[2][:4])}</div><div class="nt">Labor out fourth; {lab_out[3][1]:.0f}% of its votes go to {lab_out[3][0]}.</div></div>'
       f'<div class="st"><div class="sl">Last three</div><div class="cs">{chips(on_out[2][:3])}</div><div class="nt">One Nation out; {on_out[3][1]:.0f}% of its votes go to {on_out[3][0]}.</div></div>'
       f'<div class="st fin"><div class="sl">Our projection</div><div class="cs">{chips(pair)}</div></div>')
vis = (f'<div class="card mp">{m}<div class="k">{key}<em>booths led on first preferences</em></div><div class="g4">{pan}</div></div>'
       f'<div class="card ld"><div class="h3">How the Greens get from fourth to the final two</div>{lad}</div>'
       '<div class="fine">VEC first preferences, count to 9:25 pm Monday, all election-day booths in. Path: the Atlas model’s exclusions with this year’s how-to-vote cards and past flows, '
       'including the votes still to come. Family First’s Harisopoulos was disendorsed but is on the ballot. Estimates, not results.</div>')
CSS2 = (f'.vis{{margin:8px 0 6px}}.mp{{padding:6px 10px 10px}}.k{{display:flex;flex-wrap:wrap;gap:6px 16px;font-size:15px;color:{INK};justify-content:center;margin-top:4px}}.k i{{display:inline-block;width:12px;height:12px;border-radius:50%;margin-right:5px}}.k em{{font-style:normal;color:{MUTED}}}'
        f'.g4{{display:grid;grid-template-columns:repeat(4,1fr);gap:8px;margin-top:8px}}.p{{border:1px solid {LINE};border-radius:10px;padding:6px 10px}}.p b{{display:block;font-size:17px;color:{NAVY}}}.p span{{font-size:13.5px;color:{INK}}}'
        f'.ld{{padding:10px 16px;margin-top:10px}}.h3{{font-size:17px;font-weight:800;color:{NAVY};margin-bottom:4px}}.st{{display:grid;grid-template-columns:150px 1fr;gap:4px 12px;align-items:center;padding:5px 0;border-top:1px solid {LINE}}}'
        f'.sl{{font-size:13.5px;font-weight:700;color:{MUTED}}}.cs{{display:flex;gap:6px}}.ch{{background:#F7F4EE;border-radius:6px;padding:3px 8px;display:flex;align-items:baseline;gap:5px}}.ch b{{font-size:15px;color:{NAVY}}}.ch span{{font-size:12px;color:{MUTED}}}.ch em{{font-style:normal;font-weight:800;font-size:15px;color:{NAVY}}}'
        f'.nt{{grid-column:2;font-size:13.5px;color:{INK}}}.st.fin .ch{{background:#fff;border:1px solid {LINE}}}.st.fin .ch em{{font-size:18px}}.fine{{margin-top:6px}}')
card('h76_bendigo_west', 'Bendigo West', 'From fourth to the final two?',
     f'Four parties lead booths. The Greens start fourth but pass Labor and then lead the last three. <b>One Nation’s preferences decide it</b>: our projection, Nationals {pair[0][1]:.0f}–{pair[1][1]:.0f}.',
     vis, 'Every booth, every count.', foot_a='Live at', h1=84, css=CSS2 + '.a{font-size:24px}.q{font-size:28px}')
cards.done()
print(lead, [(s[0][0], round(s[1], 1), s[3]) for s in steps])
