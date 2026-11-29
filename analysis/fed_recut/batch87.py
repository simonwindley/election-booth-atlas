"""Batch 87: h48 Williamstown booth map + three-way count. Map: first-preference leader at each election-day booth (VEC, size = votes).
Count stages: Atlas model (patch/t_will.mjs output in will_model.json)."""
import json, gzip, math, os
import cards
from cards import card, legend, seatmap, NAVY, INK, MUTED, LINE, COL
L = json.load(open('/tmp/claude-0/sp/eba/site/data/live/latest.json')); c = L['contests']['vic-williamstown']; P = {k['candidate_id']: k for k in c['candidates']}
M = json.load(open('/tmp/claude-0/sp/social/will_model.json'))
tot = sum(k['fp_votes'] for k in c['candidates']); pct = round(100 * tot / c['enrolment'])
G = json.load(gzip.open('/tmp/claude-0/sp/eba/site/data/booths.json.gz')); GC = G['cols']; geo = {}
for r in G['rows']:
    d = dict(zip(GC, r))
    if d['contest_id'] == 'vic-williamstown' and d['lat']: geo.setdefault(d['booth_id'], [d['lon'], d['lat']])
for k, v in json.load(open('/tmp/claude-0/sp/eba/site/data/booth_geo_2026.json'))['booths'].items():
    if k.startswith('vic-williamstown-') and k not in geo: geo[k] = [v[1], v[0]]
seen = {}
for k, v in geo.items():
    key = (round(v[0], 4), round(v[1], 4))
    if key in seen: v[0] += 0.003
    seen[key] = 1
C2 = dict(COL); C2['OTH'] = '#8C7B6B'
dots, lead, unm, near = [], {}, [], []
for bid, b in c['booths'].items():
    t = sum((b.get('fp') or {}).values())
    if b['type'] != 'ordinary' or t < 50: continue
    srt = sorted(b['fp'].items(), key=lambda x: -x[1]); w = srt[0][0]; p = P[w]['party']
    lead[p] = lead.get(p, 0) + 1
    if (srt[0][1] - srt[1][1]) / t < 0.01: near.append(b['name'])
    if bid in geo: dots.append((geo[bid][0], geo[bid][1], C2.get(p, '#888'), 4 + math.sqrt(t) / 5))
    else: unm.append(b['name'])
print('lead', lead, 'unmapped', unm, 'near', near)
NM = {'LIB': 'Liberal', 'ALP': 'Labor', 'GRN': 'Greens', 'ONP': 'One Nation'}
lg = legend([(f'{NM[p]} {lead.get(p, 0)}', C2[p]) for p in ('GRN', 'ALP', 'LIB') if lead.get(p)])
mp = (f'<div class="pn"><div class="ct">Who topped each booth<span>first preferences on election day; bigger dot, more votes</span></div>'
      f'{seatmap("vic_la_2022", "vic-williamstown", dots, (), W=440, H=470, pad=6)}{lg}</div>')
S = M['stages']; mx = max(max(d.values()) for d in S) * 1.04
gap1 = max(S[1][p] for p in ('ALP', 'LIB', 'GRN')) - min(S[1][p] for p in ('ALP', 'LIB', 'GRN')); gap2 = abs(S[2]['ALP'] - S[2]['GRN'])
def stage(t, d, hl=None):
    rows = ''.join(f'<div class="r"><span>{NM[p]}</span><div class="t"><i style="width:{100 * v / mx:.1f}%;background:{C2[p]}"></i></div><b>{v:,}</b></div>' for p, v in sorted(d.items(), key=lambda x: -x[1]))
    return f'<div class="st"><h3>{t}</h3>{rows}' + (f'<div class="hl">{hl}</div>' if hl else '') + '</div>'
tb = stage('First preferences', S[0]) + stage('After the minor candidates', S[1], f'Three within {gap1:,} votes') + stage('After One Nation', S[2], f'Labor and Greens {gap2:,} apart')
F = M['final']
cnt = (f'<div class="pn cn"><div class="ct">How the count could run<span>Atlas projection, VEC count so far ({pct}% of enrolment)</span></div>{tb}'
       ''
       f'<div class="fin"><div><h4>If Labor makes the final two</h4><div class="pair"><i style="width:{F["ALP"]:.1f}%;background:{COL["ALP"]}">Labor {F["ALP"]:.1f}</i><i style="width:{100 - F["ALP"]:.1f}%;background:{COL["LIB"]}">{100 - F["ALP"]:.1f}</i></div></div>'
       f'<div><h4>If the Greens make it</h4><div class="pair"><i style="width:{F["GRN"]:.1f}%;background:{COL["GRN"]}">Greens {F["GRN"]:.1f}</i><i style="width:{100 - F["GRN"]:.1f}%;background:{COL["LIB"]}">{100 - F["GRN"]:.1f}</i></div></div></div></div>')
vis = ('<div class="row2">' + mp + cnt + '</div>' + f'<div class="fine">Projection, not a result. VEC count to {M["ts"]}; preferences modelled from past counts{M.get("cards_note", "")}, tuned to this year\'s two-candidate counts. '
       f'A {gap2}-vote gap is far inside the model\'s margin of error; the VEC\'s three-candidate count (Labor, Liberal, Greens) will settle it.</div>')
CSS = (f'.vis{{margin:10px 0 6px;justify-content:flex-start;gap:10px}}.row2{{display:flex;gap:12px}}.row2>.pn{{flex:1;min-width:0}}.row2>.pn:first-child{{flex:0 0 470px}}'
       f'.st{{margin-top:12px;padding-top:8px;border-top:1px solid #F1EDE4}}.st h3{{font-size:15.5px;color:{NAVY};margin:0 0 3px}}.r{{display:grid;grid-template-columns:92px 1fr 62px;gap:8px;align-items:center;margin-top:4px}}.r span{{font-size:15.5px;font-weight:700;color:{INK}}}.r .t{{height:16px;background:#F4F1EA;border-radius:3px;position:relative}}.r i{{position:absolute;left:0;top:0;bottom:0;border-radius:3px}}.r b{{text-align:right;font-size:15.5px;color:{INK};font-variant-numeric:tabular-nums}}.hl{{display:inline-block;margin-top:6px;font-size:14px;font-weight:800;color:{NAVY};background:#FFF3C4;border-radius:6px;padding:1px 7px}}'
       f'.pn{{background:#fff;border:1px solid {LINE};border-radius:18px;padding:12px 18px 12px}}'
       f'.ct{{font-size:19px;font-weight:800;color:{NAVY};margin-bottom:6px}}.ct span{{display:block;font-weight:500;color:{MUTED};font-size:13.5px;margin-top:1px}}'
       f'.mlg{{font-size:16px;margin-top:8px;gap:16px}}'
       f'.ct3{{width:100%;border-collapse:collapse;font-size:16px;color:{INK}}}.ct3 th{{font-size:13px;color:{MUTED};text-align:right;font-weight:700;padding:3px 8px;border-bottom:1px solid {LINE}}}'
       f'.ct3 td{{text-align:right;padding:5px 8px;border-bottom:1px solid #F1EDE4;font-variant-numeric:tabular-nums}}.ct3 td.n{{text-align:left;font-weight:700}}.ct3 td i{{display:inline-block;width:9px;height:9px;border-radius:50%;margin-right:6px}}'
       f'.ct3 td.h{{background:#FFF3C4;font-weight:800}}.ct3 td.x{{color:{MUTED};font-size:13px}}'
       f'.tags{{margin-top:8px;display:flex;gap:8px}}.tags b{{font-size:14px;color:{NAVY};background:#FFF3C4;border-radius:6px;padding:2px 8px}}'
       f'.fin{{display:flex;flex-direction:column;gap:8px;margin-top:12px;padding-top:8px;border-top:1px solid {LINE}}}.fin>div{{flex:1}}.fin h4{{font-size:13.5px;color:{MUTED};margin:0 0 4px}}'
       f'.pair{{display:flex;height:32px;border-radius:5px;overflow:hidden}}.pair i{{font-style:normal;color:#fff;font-weight:800;font-size:14px;display:flex;align-items:center;padding:0 8px;white-space:nowrap}}.pair i:last-child{{justify-content:flex-end}}')
card('h48_williamstown_map', 'Williamstown: three-way photo finish', 'Labor, Liberal or Greens? The booths split three ways, and so might the count.',
     f'On our projection, One Nation\'s preferences lift the Liberal clear, leaving Labor and the Greens {gap2} votes apart for the last spot.',
     vis, 'Every booth, every seat.', foot_a='Live at', h1=54, css=CSS)
cards.done()
alt = (f'Election Booth Atlas card titled "Williamstown: three-way photo finish". Labor, Liberal or Greens? A map of Williamstown\'s election-day booths coloured by who topped the first-preference vote: Greens {lead.get("GRN", 0)}, Labor {lead.get("ALP", 0)}, Liberal {lead.get("LIB", 0)}; '
       'the Greens lead the Yarraville, Spotswood, Kingsville and Brooklyn side, Labor the Altona and Newport booths, the Liberals Seaholme and western Williamstown. '
       f'How the count could run, on the Atlas projection: first preferences Liberal {S[0]["LIB"]:,}, Labor {S[0]["ALP"]:,}, Greens {S[0]["GRN"]:,}, One Nation {S[0]["ONP"]:,}; after the minor candidates Labor {S[1]["ALP"]:,}, Liberal {S[1]["LIB"]:,}, Greens {S[1]["GRN"]:,}, One Nation {S[1]["ONP"]:,}; '
       f'after One Nation Liberal {S[2]["LIB"]:,}, Labor {S[2]["ALP"]:,}, Greens {S[2]["GRN"]:,}, so Labor and the Greens are {gap2} votes apart. Final two: Labor {F["ALP"]:.1f} v Liberal, or Greens {F["GRN"]:.1f} v Liberal. Projection, not a result; the VEC\'s three-candidate count will settle it.')
alt_x = (f'Card: "Williamstown: three-way photo finish" (Atlas projection, not a result). Booth map: Greens top {lead.get("GRN", 0)} booths, Labor {lead.get("ALP", 0)}, Liberals {lead.get("LIB", 0)}. '
         f'After the minor candidates: Labor {S[1]["ALP"]:,}, Liberal {S[1]["LIB"]:,}, Greens {S[1]["GRN"]:,}. After One Nation\'s preferences: Liberal {S[2]["LIB"]:,}, Labor {S[2]["ALP"]:,}, Greens {S[2]["GRN"]:,}, {gap2} votes apart. '
         f'Final two: Labor {F["ALP"]:.1f} or Greens {F["GRN"]:.1f} v Liberal. The VEC\'s three-candidate count will settle it.')
json.dump(dict(alt=alt, alt_x=alt_x, lead=lead, gap=gap2, model=M), open('h48.json', 'w')); print(len(alt), len(alt_x))
