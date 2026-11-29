"""Batch 84: h45 Narracan ties. Four booths where Liberal and One Nation are exactly level on first preferences (VEC voting-centre page, checked 29 Nov).
Booths with at least 30 votes for each: typical gap ~50; chance expectation ~0.1 exact ties (density of gaps within 30 votes of zero)."""
import json, math, datetime as dt
import cards
from cards import card, NAVY, INK, MUTED, LINE, COL
E = '/tmp/claude-0/sp/eba/'
L = json.load(open(E + 'site/data/live/latest.json')); c = L['contests']['vic-narracan']
pty = {k['candidate_id']: k['party'] for k in c['candidates']}; inv = {v: k for k, v in pty.items()}
B = [b for b in c['booths'].values() if b.get('fp')]
big = [b for b in B if min(b['fp'][inv['LIB']], b['fp'][inv['ONP']]) >= 30]
D = sorted(((b['fp'][inv['LIB']] - b['fp'][inv['ONP']]), b['name']) for b in big)
ties = [b for b in big if b['fp'][inv['LIB']] == b['fp'][inv['ONP']]]
ties.sort(key=lambda b: -b['total'])
med = sorted(abs(x) for x, _ in D)[len(D) // 2]
W = 30; k = sum(1 for x, _ in D if 0 < abs(x) <= W); lam = k / len(D) / (2 * W) * len(D)
p4 = 1 - sum(math.exp(-lam) * lam ** i / math.factorial(i) for i in range(len(ties)))
tcp = {pty[t['candidate_id']]: float(t['pct'].rstrip('%')) for t in c['tcp_total']}
print(len(big), 'booths; ties', [b['name'] for b in ties], 'median gap', med, 'expected', round(lam, 2), 'P', p4, tcp)
# strip chart
Wd, H, L0, R0 = 900, 230, 62, 62; X0, X1 = -330, 330
fx = lambda v: L0 + (Wd - L0 - R0) * (max(X0, min(X1, v)) - X0) / (X1 - X0)
g = f'<line x1="{L0}" x2="{Wd - R0}" y1="150" y2="150" stroke="{LINE}" stroke-width="2"/>'
g += ''.join(f'<line x1="{fx(t):.1f}" x2="{fx(t):.1f}" y1="145" y2="155" stroke="#B9B2A4"/><text x="{fx(t):.1f}" y="176" font-size="15" fill="{MUTED}" text-anchor="middle">{"level" if t == 0 else f"{abs(t)}"}</text>' for t in range(-300, 301, 100))
g += f'<text x="{fx(-300):.1f}" y="204" font-size="15" font-weight="700" fill="{COL["ONP"]}" text-anchor="start">← One Nation ahead by</text><text x="{fx(300):.1f}" y="204" font-size="15" font-weight="700" fill="{COL["LIB"]}" text-anchor="end">Liberal ahead by →</text>'
g += f'<line x1="{fx(0):.1f}" x2="{fx(0):.1f}" y1="20" y2="150" stroke="{NAVY}" stroke-dasharray="4 4" stroke-width="1.5"/>'
# dots: stack overlapping
used = {}
for x, nm in D:
    if x == 0: continue
    cx = fx(x); slot = 0
    while any(abs(cx - u) < 15 for u in used.get(slot, [])): slot += 1
    used.setdefault(slot, []).append(cx)
    arrow = abs(x) > X1
    g += f'<circle cx="{cx:.1f}" cy="{136 - slot * 15:.1f}" r="6.5" fill="#B9B2A4" fill-opacity=".85"/>' + (f'<text x="{cx + (12 if x > 0 else -12):.1f}" y="{140 - slot * 15:.1f}" font-size="12" fill="{MUTED}" text-anchor="{"start" if x > 0 else "end"}">{abs(x)}</text>' if arrow else '')
for i, b in enumerate(ties):
    g += f'<circle cx="{fx(0):.1f}" cy="{136 - i * 17:.1f}" r="7.5" fill="#D4A017" stroke="#fff" stroke-width="1.5"/>'
g += f'<text x="{fx(0) + 14:.1f}" y="{136 - 3 * 17 - 14:.1f}" font-size="15" font-weight="800" fill="{NAVY}">4 booths exactly level</text>'
strip = f'<svg viewBox="0 0 {Wd} {H}" width="100%">{g}</svg>'
rows = ''.join(f'<tr><td class="bn">{b["name"]}</td><td style="color:{COL["LIB"]}"><b>{b["fp"][inv["LIB"]]}</b></td><td style="color:{COL["ONP"]}"><b>{b["fp"][inv["ONP"]]}</b></td><td>{sum(v for kk, v in b["fp"].items() if kk not in (inv["LIB"], inv["ONP"]))}</td><td>{b["informal"]}</td><td>{b["total"]}</td></tr>' for b in ties)
tbl = f'<table class="tt"><tr><th>Booth</th><th>Liberal</th><th>One Nation</th><th>Others</th><th>Informal</th><th>Total</th></tr>{rows}</table>'
vis = (f'<div class="pn"><div class="ct">Liberal minus One Nation, first preferences<span>each dot one of the {len(big)} Narracan booths with at least 30 votes for each</span></div>{strip}</div>'
       f'<div class="pn">{tbl}<div class="nt">Each row adds up to its booth total, and the separate two-candidate count at these booths looks normal, so the figures may well be right. The VEC\'s formal recheck will confirm them. '
       f'<b>It doesn\'t change the result</b>: on the two-candidate count so far, Liberal {tcp["LIB"]:.1f}, One Nation {tcp["ONP"]:.1f}.</div></div>'
       f'<div class="fine">VEC Narracan results by voting centre, checked 29 Nov. How unusual: given how far apart the two candidates are across the seat\'s booths, chance alone would give about {lam:.1f} exact ties; four or more would be expected far less than once in 10,000 elections.</div>')
CSS = (f'.vis{{margin:14px 0 8px;justify-content:flex-start;gap:12px}}.pn{{background:#fff;border:1px solid {LINE};border-radius:18px;padding:14px 20px 12px}}'
       f'.ct{{font-size:20px;font-weight:800;color:{NAVY}}}.ct span{{display:block;font-weight:500;color:{MUTED};font-size:15px;margin-top:2px}}'
       f'.tt{{width:100%;border-collapse:collapse;font-size:19px;color:{INK}}}.tt th{{text-align:right;font-size:14px;color:{MUTED};font-weight:700;padding:4px 8px;border-bottom:1px solid {LINE}}}.tt th:first-child,.tt td.bn{{text-align:left}}'
       f'.tt td{{text-align:right;padding:7px 8px;border-bottom:1px solid #F1EDE4}}.tt td.bn{{font-weight:700;color:{NAVY}}}'
       f'.nt{{font-size:17px;color:{INK};line-height:1.4;margin-top:12px}}.nt b{{color:{NAVY}}}')
card('h45_narracan_ties', 'Four exact ties in Narracan', 'Liberal and One Nation level to the vote at four booths. Worth a second look?',
     f'At the seat\'s other booths they\'re usually about {med} votes apart, so four exact ties is a curious stand out.',
     vis, 'Every booth, every seat.', foot_a='Live at', h1=74, css=CSS)
cards.done()
alt = (f'Election Booth Atlas card titled "Four exact ties in Narracan": Liberal and One Nation level to the vote at four booths. Worth a second look? At the seat\'s other booths they\'re usually about {med} votes apart, so four exact ties is a curious stand out. '
       f'A strip chart of the {len(big)} Narracan booths with at least 30 votes for each, by Liberal minus One Nation first preferences, shows the dots spread widely, with four sitting exactly on level. '
       + 'The four: ' + '; '.join(f'{b["name"]}, Liberal {b["fp"][inv["LIB"]]}, One Nation {b["fp"][inv["ONP"]]}, total {b["total"]}' for b in ties) + '. '
       f'Each row adds up to its booth total and the separate two-candidate count looks normal, so the figures may well be right; the VEC\'s formal recheck will confirm them. '
       f'It doesn\'t change the result: two-candidate count so far Liberal {tcp["LIB"]:.1f}, One Nation {tcp["ONP"]:.1f}. By chance alone about {lam:.1f} exact ties would be expected; four or more far less than once in 10,000.')
json.dump(dict(alt=alt, ties=[b['name'] for b in ties], lam=lam, p=p4, med=med, tcp=tcp), open('h45.json', 'w')); print(len(alt))
