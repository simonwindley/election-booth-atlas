"""Batch 118: h80 the retiring-MP penalty (closes the loop on p17_retiring). Built on batch110; adds seats whose MP retired (c2026_retiring, LA; ret_rows.json).
Original batch110 notes: soph.py rows (soph_rows.json): each re-contesting MP's party first-preference change since 2022, minus that
party's median change across all seats (counted so far, feed 12:42 UTC 30 Nov, VEC count to 9:25 pm Monday; 2022 shares of formal votes).
History: model_findings 'Sophomore surge (pts) [Victoria, state]' 2.38 [1.69, 3.03]."""
import json, statistics as st, collections
import cards
from cards import card, NAVY, INK, MUTED, LINE, COL
rows = json.load(open('/tmp/claude-0/sp/soph_rows.json'))
base = {}
L = json.load(open('/tmp/claude-0/sp/eba/site/data/live/latest.json'))['contests']
import gzip
cp = json.load(gzip.open('/tmp/claude-0/sp/eba/site/data/contest_party.json.gz')); P22 = collections.defaultdict(collections.Counter)
g = lambda p: 'COAL' if p in ('LIB', 'NAT', 'LNP', 'COAL') else p
for r in cp['rows']:
    if r[0] == 'vic2022' and r[2] != 'INFORMAL': P22[r[1]][g(r[2])] += r[3]
S26 = {}
for c, v in L.items():
    d = collections.Counter(); [d.update({g(x['party']): x['fp_votes'] or 0}) for x in v['candidates']]; t = sum(d.values())
    if t: S26[c] = {k: 100 * x / t for k, x in d.items()}
S22 = {c: {k: 100 * x / sum(v.values()) for k, x in v.items()} for c, v in P22.items()}
for p in ('ALP', 'COAL', 'GRN'): base[p] = st.median([S26[c][p] - S22[c][p] for c in S26 if c in S22 and S22[c].get(p) and S26[c].get(p)])
grp = lambda cat: 'First-term MPs' if cat.startswith('first-term') else ('By-election winners' if cat.startswith('by-election') else 'Longer-serving MPs')
G = collections.defaultdict(list)
for cid, n, p, cat, a, b in rows: G[grp(cat)].append(((b - a) - base[p], p, n))
for seat, n, p, a, b, rel in json.load(open('/tmp/claude-0/sp/ret_rows.json')): G['Seats where the MP retired'].append((rel, p, n))
med = {k: st.median(v[0] for v in vs) for k, vs in G.items()}
gap = med['First-term MPs'] - med['Longer-serving MPs']
print({k: (len(v), round(med[k], 1)) for k, v in G.items()}, 'gap', round(gap, 1), 'base', {k: round(v, 1) for k, v in base.items()})
assert len(G['First-term MPs']) == 22 and len(G['Longer-serving MPs']) == 39 and len(G['Seats where the MP retired']) == 18
pen = med['Longer-serving MPs'] - med['Seats where the MP retired']
X0, X1, W = -28, 10, 900
fx = lambda v: 140 + (min(max(v, X0), X1) - X0) / (X1 - X0) * (W - 160)
svg = f'<svg viewBox="0 0 {W} 380" width="100%">'
for t in range(X0, X1 + 1, 4):
    svg += f'<line x1="{fx(t):.0f}" y1="20" x2="{fx(t):.0f}" y2="342" stroke="{"#9A9384" if t == 0 else "#E6E0D4"}" stroke-width="{2 if t == 0 else 1}"/>'
    svg += f'<text x="{fx(t):.0f}" y="364" font-size="14" fill="{MUTED}" text-anchor="middle">{t:+d}</text>'.replace('+0', '0')
for i, k in enumerate(['First-term MPs', 'Longer-serving MPs', 'Seats where the MP retired']):
    y = 70 + i * 110; vs = G[k]
    svg += f'<text x="0" y="{y - 22}" font-size="17" font-weight="800" fill="{NAVY}">{k}</text><text x="0" y="{y - 2}" font-size="14" fill="{MUTED}">{len(vs)} MPs</text>'
    cnt = collections.Counter()
    for v, p, n in sorted(vs):
        b = round(v * 2) / 2; cnt[b] += 1; off = (cnt[b] - 1) * 9 * (1 if cnt[b] % 2 else -1)
        svg += f'<circle cx="{fx(v):.1f}" cy="{y + off * 1.0:.1f}" r="7" fill="{COL.get(p, COL["OTH"]) if p != "COAL" else COL["LIB"]}" fill-opacity=".75" stroke="#fff" stroke-width="1.2"/>'
    svg += f'<line x1="{fx(med[k]):.1f}" y1="{y - 26}" x2="{fx(med[k]):.1f}" y2="{y + 26}" stroke="{NAVY}" stroke-width="3.5"/><text x="{fx(med[k]) + 8:.1f}" y="{y - 16}" font-size="15" font-weight="800" fill="{NAVY}">median {med[k]:+.1f}</text>'
svg += '</svg>'
vis = (f'<div class="card sp"><div class="h3">Each MP’s party vote change since 2022, against their party’s typical seat<span>points; first preferences</span></div>{svg}'
       f'<div class="ky"><span><i style="background:{COL["ALP"]}"></i>Labor</span><span><i style="background:{COL["LIB"]}"></i>Coalition</span><span><i style="background:{COL["GRN"]}"></i>Greens</span></div></div>'
       f'<div class="row3"><div class="bx"><span>Retiring-MP penalty, 2026</span><b>{pen:.1f}</b><em>points below MPs who stood again</em></div>'
       f'<div class="bx"><span>Victorian history, 1999–2022</span><b>2.6</b><em>points (likely range 1.4 to 3.8)</em></div>'
       f'<div class="bx wide"><span>Where it bit hardest</span><p>The Nationals’ open seats in the country: Gippsland East and Murray Plains fell about 26 points more than the Coalition’s typical seat, where One Nation surged. Labor’s ten open seats ran about a point behind its MPs who stood again.</p></div></div>'
       f'<div class="fine">First preferences counted so far (VEC count to 9:25 pm Monday) v 2022 on the same boundaries. Each dot: a seat, the MP’s party’s change there minus that party’s median change across all seats '
       f'(Labor {base["ALP"]:+.1f}, Coalition {base["COAL"]:+.1f}, Greens {base["GRN"]:+.1f}). Retired: 18 MPs who did not stand again, including one who withdrew in January. By-election winners not shown.</div>')
CSS = (f'.vis{{margin:12px 0 8px}}.sp{{padding:12px 20px 10px}}.h3{{font-size:18px;font-weight:800;color:{NAVY};margin-bottom:4px}}.h3 span{{font-weight:500;color:{MUTED};font-size:14px;margin-left:8px}}'
       f'.ky{{display:flex;gap:18px;font-size:14.5px;color:{INK};margin-top:2px}}.ky i{{display:inline-block;width:12px;height:12px;border-radius:50%;margin-right:6px;opacity:.8}}'
       f'.row3{{display:grid;grid-template-columns:1fr 1fr 1.6fr;gap:10px;margin-top:10px}}.bx{{background:#fff;border:1px solid {LINE};border-radius:14px;padding:10px 14px}}'
       f'.bx span{{display:block;font-size:14px;font-weight:700;color:{MUTED}}}.bx b{{font-size:40px;font-weight:800;color:{NAVY};line-height:1.1}}.bx em{{display:block;font-style:normal;font-size:14px;color:{MUTED}}}'
       f'.bx p{{margin:4px 0 0;font-size:15px;line-height:1.35;color:{INK}}}.fine{{margin-top:8px}}')
card('h80_retiring', 'The retiring-MP penalty', 'Did parties pay for losing their sitting MP?',
     f'Yes, about as usual. Where the MP retired, the party ran <b>{pen:.1f} points</b> behind seats where its MP stood again, close to Victorian history.',
     vis, 'How did your MP go?', foot_a='Find out at', h1=80, css=CSS)
cards.done()
