"""Batch 120: h82 Geelong, for @MattH093's "what are preference flows doing in Geelong?" (1 Dec). VEC count to 11:44 am Tue
(feed 00:44 UTC 1 Dec, latest_0044.json); the Atlas projection's exclusion path (vid/lad_vic-geelong.json from geel2.mjs, model after
the 1 Dec expected-vote fixes). Sensitivity: the same path with One Nation's share to the Liberal varied, the rest of its votes split
Labor:Greens as in the model (14:19), Labor's votes 21:79 Liberal:Greens."""
import json, math
src = open('batch38.py').read().split("def build(")[0].replace("/mnt/user-data/uploads/Election Analyser/site/data/live/latest.json", "/tmp/claude-0/sp/latest_0044.json")
exec(src)
r = json.load(open('/tmp/claude-0/sp/vid/lad_vic-geelong.json')); C = {f['id']: (f['name'], f['party'], f['votes']) for f in r['fp']}; T = r['formal']
tot = {k: C[k][2] for k in C}; before = {}
for s in r['ladder']:
    before[s['id']] = dict(tot)
    tot[s['id']] = 0
    for k, v in (s['to'] or {}).items(): tot[k] = tot.get(k, 0) + v
ids = {C[k][1]: k for k in C}
lib, alp, grn, onp = ids['LIB'], ids['ALP'], ids['GRN'], ids['ONP']
on = next(s for s in r['ladder'] if s['id'] == onp); la = next(s for s in r['ladder'] if s['id'] == alp)
b4 = before[onp]                                              # totals just before One Nation is excluded
sL = on['to'][lib] / on['votes']; aR = on['to'][alp] / (on['votes'] - on['to'][lib]); lL = la['to'][lib] / la['votes']
def lib2cp(s):
    rest = on['votes'] * (1 - s); a = b4[alp] + rest * aR; g = b4[grn] + rest * (1 - aR)
    L_ = b4[lib] + on['votes'] * s
    if a < g: return 100 * (L_ + a * lL) / T, 'GRN'
    return 100 * (L_ + g * 0.2) / T, 'ALP'
base, opp = lib2cp(sL)
assert opp == 'GRN' and abs(base - 100 * r['pair'][0]['share']) < 0.15, (base, r['pair'])
lo, hi = 0.35, 0.85; xs = [lo + i * (hi - lo) / 100 for i in range(101)]
even = min(xs, key=lambda s: abs(lib2cp(s)[0] - 50))
gap = b4[grn] - b4[alp]; flip = (gap + (on['votes'] - on['to'][lib]) * 0) / 1
print('ONP to Lib %.1f%%, Lab:Grn of rest %.0f:%.0f, Labor to Lib %.0f%%; base Lib %.1f; even at %.1f%%; Greens ahead of Labor by %d before ONP'
      % (100 * sL, 100 * aR, 100 * (1 - aR), 100 * lL, base, 100 * even, gap))
# Greens stay second unless the rest of One Nation's votes go Labor's way by more than the gap
rest = on['votes'] * (1 - sL); need = (rest + gap) / 2 / rest     # Labor's share of One Nation's non-Liberal votes needed to pass the Greens
# chart
W, H, pl, pr, pt, pb = 470, 300, 46, 14, 16, 40; y0, y1 = 44, 58
X = lambda s: pl + (s - lo) / (hi - lo) * (W - pl - pr); Y = lambda v: pt + (y1 - v) / (y1 - y0) * (H - pt - pb)
path = ' '.join(('M' if i == 0 else 'L') + f'{X(s):.1f},{Y(lib2cp(s)[0]):.1f}' for i, s in enumerate(xs))
gx = ''.join(f'<line x1="{X(s)}" x2="{X(s)}" y1="{pt}" y2="{H - pb}" stroke="#EEE9DF"/><text x="{X(s)}" y="{H - pb + 18}" text-anchor="middle" font-size="13" fill="{MUTED}">{int(s * 100)}%</text>' for s in (0.4, 0.5, 0.6, 0.7, 0.8))
gy = ''.join(f'<line x1="{pl}" x2="{W - pr}" y1="{Y(v)}" y2="{Y(v)}" stroke="#EEE9DF"/><text x="{pl - 6}" y="{Y(v) + 4}" text-anchor="end" font-size="13" fill="{MUTED}">{v}</text>' for v in (46, 50, 54, 58))
svg = (f'<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}">{gx}{gy}'
       f'<rect x="{pl}" y="{Y(50)}" width="{W - pl - pr}" height="{Y(y0) - Y(50)}" fill="{COL["GRN"]}" opacity=".08"/>'
       f'<line x1="{pl}" x2="{W - pr}" y1="{Y(50)}" y2="{Y(50)}" stroke="{NAVY}" stroke-width="1.5" stroke-dasharray="5 4"/>'
       f'<path d="{path}" fill="none" stroke="{COL["LIB"]}" stroke-width="4"/>'
       f'<circle cx="{X(sL)}" cy="{Y(base)}" r="7" fill="{COL["LIB"]}" stroke="#fff" stroke-width="2"/>'
       f'<text x="{W - pr}" y="{Y(base) + 26}" text-anchor="end" font-size="14" font-weight="700" fill="{NAVY}">our model: {100 * sL:.0f}% → {base:.1f}%</text>'
       f'<circle cx="{X(even)}" cy="{Y(50)}" r="6" fill="#fff" stroke="{NAVY}" stroke-width="2"/>'
       f'<text x="{X(even) - 8}" y="{Y(50) - 10}" text-anchor="end" font-size="14" font-weight="700" fill="{NAVY}">line ball at ~{100 * even:.0f}%</text>'
       f'<text x="{pl + 6}" y="{Y(46.4)}" font-size="13" fill="{COL["GRN"]}" font-weight="700">Greens win</text>'
       f'<text x="{(pl + W - pr) / 2}" y="{H - 4}" text-anchor="middle" font-size="13.5" font-weight="700" fill="{INK}">share of One Nation’s votes to the Liberal</text></svg>')
# map: booths by who leads on first preferences
c, bs, miss = seat('vic-geelong')
dots = [(b['ll'][1], b['ll'][0], col(b['sh'][0][1]), 3.5 + 1.1 * math.sqrt(b['t'] / 100)) for b in bs if b['ll'] and b['rep']]
lead = {}
for b in bs:
    if b['rep']: lead[b['sh'][0][1]] = lead.get(b['sh'][0][1], 0) + 1
m = seatmap('vic_la_2022', 'vic-geelong', dots, [], W=330, H=300, pad=10)
key = ''.join(f'<span><i style="background:{col(p)}"></i>{PN.get(p, p)} {n}</span>' for p, n in sorted(lead.items(), key=lambda x: -x[1]))
# path chips
def chips(rows): return ''.join(f'<div class="ch" style="border-left:6px solid {col(p)}"><b>{nm}</b><span>{PN.get(p, p)}</span><em>{v:.1f}</em></div>' for nm, p, v in rows)
fp4 = sorted(((C[k][0], C[k][1], 100 * C[k][2] / T) for k in C), key=lambda x: -x[2])[:4]
pre = sorted(((C[k][0], C[k][1], 100 * b4[k] / T) for k in (lib, grn, alp, onp)), key=lambda x: -x[2])
pre_l = sorted(((C[k][0], C[k][1], 100 * before[alp][k] / T) for k in (lib, grn, alp)), key=lambda x: -x[2])
fin = [(C[x['id']][0], C[x['id']][1], 100 * x['share']) for x in r['pair']]
lad = (f'<div class="st"><div class="sl">First preferences (projected)</div><div class="cs">{chips(fp4)}</div></div>'
       f'<div class="st"><div class="sl">After the four smallest (Socialists, Family First, Animal Justice, Grull)</div><div class="cs">{chips(pre)}</div><div class="nt">Greens {gap:,.0f} votes clear of Labor.</div></div>'
       f'<div class="st"><div class="sl">One Nation out</div><div class="cs">{chips(pre_l)}</div><div class="nt">{100 * sL:.0f}% to Pobjoy, {100 * on["to"][grn] / on["votes"]:.0f}% Greens, {100 * on["to"][alp] / on["votes"]:.0f}% Labor.</div></div>'
       f'<div class="st fin"><div class="sl">Labor out: our projection</div><div class="cs">{chips(fin)}</div><div class="nt">Labor’s votes {100 * (1 - lL):.0f}% to the Greens.</div></div>')
vis = (f'<div class="tp2"><div class="card mp">{m}<div class="k">{key}</div><div class="k"><em>booths led on first preferences</em></div></div>'
       f'<div class="card sv"><div class="h3">One Nation’s preferences decide it</div><div class="sub">Pobjoy’s final share if One Nation’s votes split differently</div>{svg}</div></div>'
       f'<div class="card ld">{lad}</div>'
       f'<div class="fine">VEC first preferences to 11:44 am Tuesday (76% of the roll counted). Path: the Atlas model, with this year’s how-to-vote cards and past flows, including votes still to come. '
       f'Greens stay second unless One Nation’s non-Liberal votes go about {100 * need:.0f}% to Labor; the VEC is counting Liberal v Labor. Estimates, not results.</div>')
CSS2 = (f'.vis{{margin:8px 0 6px}}.tp2{{display:grid;grid-template-columns:350px 1fr;gap:10px}}.mp{{padding:6px 10px 10px}}.sv{{padding:10px 12px 6px}}'
        f'.k{{display:flex;flex-wrap:wrap;gap:4px 14px;font-size:14px;color:{INK};justify-content:center;margin-top:4px}}.k i{{display:inline-block;width:11px;height:11px;border-radius:50%;margin-right:5px}}.k em{{font-style:normal;color:{MUTED}}}'
        f'.h3{{font-size:18px;font-weight:800;color:{NAVY}}}.sub{{font-size:13.5px;color:{MUTED};margin-bottom:2px}}'
        f'.ld{{padding:6px 16px;margin-top:10px}}.st{{display:grid;grid-template-columns:170px 1fr;gap:3px 12px;align-items:center;padding:5px 0;border-top:1px solid {LINE}}}.st:first-child{{border-top:0}}'
        f'.sl{{font-size:13.5px;font-weight:700;color:{MUTED}}}.cs{{display:flex;gap:6px;flex-wrap:wrap}}.ch{{background:#F7F4EE;border-radius:6px;padding:3px 8px;display:flex;align-items:baseline;gap:5px}}.ch b{{font-size:15px;color:{NAVY}}}.ch span{{font-size:12px;color:{MUTED}}}.ch em{{font-style:normal;font-weight:800;font-size:15px;color:{NAVY}}}'
        f'.nt{{grid-column:2;font-size:13.5px;color:{INK}}}.st.fin .ch{{background:#fff;border:1px solid {LINE}}}.st.fin .ch em{{font-size:18px}}.fine{{margin-top:6px}}')
card('h82_geelong', 'Geelong', 'What are preferences doing here?',
     f'The Greens edge Labor for second on small-party preferences. Then <b>One Nation’s votes decide it</b>: our projection, Liberal {fin[0][2]:.1f}–{fin[1][2]:.1f}.',
     vis, 'Every booth, every count.', foot_a='Live at', h1=84, css=CSS2 + '.a{font-size:24px}.q{font-size:28px}')
cards.done()
print(lead, 'need Labor share of ONP rest', round(need, 2), 'missing ll', miss)
