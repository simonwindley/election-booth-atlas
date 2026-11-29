"""Batch 81 (fixed 29 Nov: Narracan excluded, it has no 2022 result): h42 Labor fell; who rose? Net change in first preferences, 2026 count so far v 2022, statewide and seat by seat:
Greens + Socialists gain v One Nation gain in each of the 88 districts (same 2022 boundaries). Net change only: says nothing about individual voters."""
import json, csv, collections, datetime as dt
import cards
from cards import card, NAVY, INK, MUTED, LINE, COL
E = '/tmp/claude-0/sp/eba/'
L = json.load(open(E + 'site/data/live/latest.json'))
TS = (dt.datetime.fromisoformat(L['fetched_at']) + dt.timedelta(hours=11)).strftime('%-I:%M %p %A').replace('Sunday', 'Sunday').lower().replace('sunday', 'Sunday').replace('monday', 'Monday')
G = lambda p: 'COAL' if p in ('LIB', 'NAT') else p
K = {r['candidate_id']: (r['contest_id'], G(r['party'])) for r in csv.DictReader(open(E + 'data/vic2022/candidates.csv'))}
a = collections.defaultdict(collections.Counter)
for r in csv.DictReader(open(E + 'data/vic2022/fp_votes.csv')):
    if r['candidate_id'] in K: a[K[r['candidate_id']][0]][K[r['candidate_id']][1]] += int(r['votes'] or 0)
b = collections.defaultdict(collections.Counter)
for cid, c in L['contests'].items():
    for k in c['candidates']: b[cid][G(k['party'])] += k['fp_votes'] or 0
sh = lambda C: {p: 100 * n / sum(C.values()) for p, n in C.items()}
ta, tb = collections.Counter(), collections.Counter()
OK = [d for d in b if sum(a.get(d, {}).values()) > 0]  # Narracan: 2022 vote deferred, no comparable result
for d in OK: ta.update(a[d]); tb.update(b[d])
A, B = sh(ta), sh(tb)
ORD = [('ALP', 'Labor'), ('ONP', 'One Nation'), ('GRN', 'Greens'), ('VSP', 'Socialists'), ('COAL', 'Lib/Nat'), ('IND', 'Independents')]
ch = {p: B.get(p, 0) - A.get(p, 0) for p, _ in ORD}
seats = []
for d in OK:
    x, y = sh(a[d]), sh(b[d])
    seats.append(dict(name=L['contests'][d]['name'], gv=y.get('GRN', 0) + y.get('VSP', 0) - x.get('GRN', 0) - x.get('VSP', 0), on=y.get('ONP', 0) - x.get('ONP', 0), alp=y.get('ALP', 0) - x.get('ALP', 0)))
exc = sorted([s for s in seats if s['gv'] > s['on']], key=lambda s: -s['gv']); n = len(seats)
print(n, 'seats; Greens+Socialists > One Nation in', len(exc), [s['name'] for s in exc]); print({p: round(v, 1) for p, v in ch.items()})
C2 = dict(COL); C2['VSP'] = '#141414'
# statewide bars
mx = 27
bars = ''.join(f'<div class="br"><span>{nm}</span><div class="bt"><u></u><i style="{"right:50%" if ch[p] < 0 else "left:50%"};width:{50 * abs(ch[p]) / mx:.1f}%;background:{C2[p]}"></i><em style="{"right" if ch[p] < 0 else "left"}:calc(50% + {50 * abs(ch[p]) / mx:.1f}% + 6px)">{ch[p]:+.1f}</em></div></div>' for p, nm in ORD)
# scatter
W, H, L0, R0, T0, B0 = 520, 500, 46, 14, 14, 46; X0, X1 = -6, 17; Y0, Y1 = 0, 45
fx = lambda v: L0 + (W - L0 - R0) * (v - X0) / (X1 - X0); fy = lambda v: T0 + (H - T0 - B0) * (Y1 - v) / (Y1 - Y0)
g = ''.join(f'<line x1="{L0}" x2="{W - R0}" y1="{fy(t):.1f}" y2="{fy(t):.1f}" stroke="#EEE9DF"/><text x="{L0 - 7}" y="{fy(t) + 4:.1f}" font-size="12" fill="{MUTED}" text-anchor="end">+{t}</text>' for t in range(0, 41, 10))
g += ''.join(f'<line x1="{fx(t):.1f}" x2="{fx(t):.1f}" y1="{T0}" y2="{H - B0}" stroke="{"#CFC8BA" if t == 0 else "#F3EFE7"}"/><text x="{fx(t):.1f}" y="{H - B0 + 17}" font-size="12" fill="{MUTED}" text-anchor="middle">{t:+d}</text>' for t in range(-4, 17, 4))
g += f'<path d="M{fx(0):.1f},{fy(0):.1f} L{fx(16):.1f},{fy(16):.1f}" stroke="{NAVY}" stroke-width="1.5" stroke-dasharray="5 4"/><text x="{fx(15.6):.1f}" y="{fy(17.6):.1f}" font-size="12" fill="{NAVY}" font-weight="700" text-anchor="end">equal gains</text>'
g += f'<text x="{fx(15.7):.1f}" y="{fy(43):.1f}" font-size="12.5" fill="{MUTED}" text-anchor="end">above the line: One Nation gained more</text>'
g += f'<text x="{(L0 + W - R0) / 2:.1f}" y="{H - 8}" font-size="12.5" fill="{MUTED}" text-anchor="middle">Greens + Socialists change since 2022 (points)</text>'
g += f'<text x="12" y="{(T0 + H - B0) / 2:.1f}" font-size="12.5" fill="{MUTED}" text-anchor="middle" transform="rotate(-90 12 {(T0 + H - B0) / 2:.1f})">One Nation change since 2022 (points)</text>'
dots = ''.join(f'<circle cx="{fx(max(X0, min(X1, s["gv"]))):.1f}" cy="{fy(max(Y0, min(Y1, s["on"]))):.1f}" r="5" fill="#B9B2A4" fill-opacity=".75"/>' for s in seats if s not in exc)
dots += ''.join(f'<circle cx="{fx(s["gv"]):.1f}" cy="{fy(s["on"]):.1f}" r="6.5" fill="{COL["GRN"]}" stroke="#fff" stroke-width="1.5"/>' for s in exc)
LB = {'Northcote': (0, -11, 'middle'), 'Preston': (-10, -8, 'end'), 'Pascoe Vale': (10, 17, 'start'), 'Brunswick': (0, 18, 'middle'), 'Richmond': (0, -11, 'middle'), 'Melbourne': (-10, 4, 'end')}
dots += ''.join(f'<text x="{fx(s["gv"]) + LB.get(s["name"], (8, 4, "start"))[0]:.1f}" y="{fy(s["on"]) + LB.get(s["name"], (8, 4, "start"))[1]:.1f}" font-size="12" font-weight="700" fill="{INK}" text-anchor="{LB.get(s["name"], (8, 4, "start"))[2]}" stroke="#fff" stroke-width="3" paint-order="stroke">{s["name"]}</text>' for s in exc)
sc = f'<svg viewBox="0 0 {W} {H}" width="100%">{g}{dots}</svg>'
IN = ['Northcote', 'Brunswick', 'Preston', 'Pascoe Vale']; SD = {x['name']: x for x in seats}
tbl = '<table class="tb"><tr><th>Inner north</th><th>Labor</th><th>Greens + Soc.</th><th>One Nation</th></tr>' + ''.join(f'<tr><td>{nm}</td><td>{SD[nm]["alp"]:+.1f}</td><td><b>{SD[nm]["gv"]:+.1f}</b></td><td>{SD[nm]["on"]:+.1f}</td></tr>' for nm in IN) + '</table>'
vis = (f'<div class="row2"><div class="pn st"><div class="ct">Statewide<span>first preferences, change since 2022 (points)</span></div>{bars}'
       f'<div class="nt">Labor, Greens and Socialists together: {A.get("ALP", 0) + A.get("GRN", 0) + A.get("VSP", 0):.0f}% in 2022, {B.get("ALP", 0) + B.get("GRN", 0) + B.get("VSP", 0):.0f}% now.</div>' + tbl + '</div>'
       f'<div class="pn sc"><div class="ct">Seat by seat<span>each dot one of the {n} districts</span></div>{sc}</div></div>'
       f'<div class="fine">VEC first preferences to {TS} Melbourne time, counted so far, v the 2022 final count on the same boundaries; Narracan left out (2022 vote deferred). Net changes only: they show how each party\'s share moved, not where individual voters went.</div>')
CSS = (f'.vis{{margin:12px 0 8px;justify-content:flex-start}}.row2{{display:flex;gap:12px}}.pn{{background:#fff;border:1px solid {LINE};border-radius:18px;padding:13px 16px 10px}}.pn.st{{flex:0.9}}.pn.sc{{flex:1.1}}'
       f'.ct{{font-size:18px;font-weight:800;color:{NAVY}}}.ct span{{display:block;font-weight:500;color:{MUTED};font-size:13px}}'
       f'.br{{display:grid;grid-template-columns:96px 1fr;gap:8px;align-items:center;margin-top:22px}}.br span{{font-size:15px;font-weight:700;color:{INK}}}'
       f'.bt{{position:relative;height:24px}}.bt u{{position:absolute;left:50%;top:-4px;bottom:-4px;border-left:1.5px solid #CFC8BA}}.bt i{{position:absolute;top:0;bottom:0;border-radius:3px}}.bt em{{position:absolute;top:2px;font-style:normal;font-weight:800;font-size:14px;color:{INK}}}'
       f'.tb{{width:100%;border-collapse:collapse;font-size:14.5px;color:{INK};margin-top:12px}}.tb th{{text-align:left;font-size:12px;color:{MUTED};font-weight:700;padding:3px 4px;border-bottom:1px solid {LINE}}}.tb td{{padding:6px 4px;border-bottom:1px solid {LINE}}}.tb b{{color:{COL["GRN"]}}}'
       f'.nt{{font-size:14.5px;color:{INK};line-height:1.4;margin-top:18px;padding-top:10px;border-top:1px solid {LINE}}}')
card('h42_labor_fell', 'Labor fell. Who rose?', 'Did the vote move to the Greens and Socialists?',
     f'In the inner north, their gains came close to Labor\'s losses. Across the state, One Nation rose far more: in <b>{n - len(exc)} of {n} seats</b> it gained more than the Greens and Socialists combined.',
     vis, 'Every booth, every seat.', foot_a='Live at', h1=80, css=CSS)
cards.done()
alt = (f'Election Booth Atlas card titled "Labor fell. Who rose?": did the vote move to the Greens and Socialists? In the inner north, their gains came close to Labor\'s losses; across the state, One Nation rose far more, gaining more than the Greens and Socialists combined in {n - len(exc)} of {n} seats. '
       f'Statewide change in first preferences since 2022: ' + ', '.join(f'{nm} {ch[p]:+.1f}' for p, nm in ORD) + f' points. Labor, Greens and Socialists together: {A.get("ALP", 0) + A.get("GRN", 0) + A.get("VSP", 0):.0f}% in 2022, {B.get("ALP", 0) + B.get("GRN", 0) + B.get("VSP", 0):.0f}% now. '
       f'A scatter of all {n} districts, Greens plus Socialists change against One Nation change: almost every seat sits above the equal-gains line. The exceptions: ' + ', '.join(f'{s["name"]} (Greens and Socialists {s["gv"]:+.1f}, One Nation {s["on"]:+.1f}, Labor {s["alp"]:+.1f})' for s in exc) + '. '
       f'Count so far v 2022 on the same boundaries; Narracan left out because its 2022 vote was deferred. Net changes only: they show how each party\'s share moved, not where individual voters went.')
json.dump(dict(alt=alt, feed=L['fetched_at']), open('h42.json', 'w')); print(len(alt))
