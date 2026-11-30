"""Batch 96: reply cards (count to 5:35 pm Monday 30 Nov, latest_0635.json; projections with the refit calibration, rows_0635.json).
h57 NWS (William Bowe), h58 Labor's seats (Kevin Bonham, X), h59 Melbourne (postals only), h60 Greens' seats (10 or 11?), h61 Melton (Kevin Bonham, Bluesky)."""
import json
import cards
from cards import card, NAVY, INK, MUTED, LINE, COL
C2 = dict(COL); C2['OTH'] = '#B9B2A4'; C2['IND'] = '#7A7F8A'
NM = {'LIB': 'Liberal', 'NAT': 'Nationals', 'ALP': 'Labor', 'GRN': 'Greens', 'ONP': 'One Nation', 'IND': 'Independent', 'VSP': 'Socialists', 'OTH': 'Others'}
D = json.load(open('/tmp/claude-0/sp/latest_0635.json'))['contests']
R = {r['cid']: r for r in json.load(open('/tmp/claude-0/sp/rows_0635.json'))}
STATUS = {'called': 'called', 'doubt': 'in doubt', 'leaning': 'leaning', 'declared': 'declared'}
def split_counted(cid):
    """first preferences on the booths whose two-candidate count covers the whole booth, and on everything else"""
    c = D[cid]; P = {k['candidate_id']: k['party'] for k in c['candidates']}; A, B = c['tcp_pair']
    cnt, rest, tcp = {}, {}, {A: 0, B: 0}; part = []
    for b in c['booths'].values():
        f = b.get('fp') or {}; T = sum(f.values()); t = b.get('tcp') or {}
        if not T: continue
        full = A in t and abs(t[A] + t[B] - T) < 0.03 * T
        if A in t:
            tcp[A] += t[A]; tcp[B] += t[B]
            if not full: part.append((b['name'], t[A] + t[B], T))
        tgt = cnt if full else rest
        for k, v in f.items(): tgt[P[k]] = tgt.get(P[k], 0) + v
    norm = lambda d: {k: 100 * v / sum(d.values()) for k, v in d.items()}
    return norm(cnt), norm(rest), sum(cnt.values()), tcp, part, P
def compare(groups, parties, labels, mx):
    h = '<div class="cmp">'
    for p in parties:
        h += f'<div class="cr"><span>{NM.get(p, p)}</span><div class="bars">'
        for g, lab in zip(groups, labels):
            v = g.get(p, 0)
            h += f'<div class="bl"><em>{lab}</em><div class="t"><i style="width:{100 * v / mx:.1f}%;background:{C2.get(p, "#999")};opacity:{1 if lab == labels[0] else .45}"></i></div><b>{v:.1f}%</b></div>'
        h += '</div></div>'
    return h + '</div>'
def splitbar(pair):
    (a, pa, sa), (b, pb, sb) = pair
    return f'<div class="pb"><i style="width:{sa}%;background:{C2.get(pa)}">{a} {sa:.1f}</i><i style="width:{sb}%;background:{C2.get(pb)}">{sb:.1f} {b}</i><u></u></div>'
def seatrow(cid, note=''):
    r = R[cid]
    return f'<div class="sr"><div class="sh"><b>{r["seat"]}</b><span>{STATUS.get(r["status"], r["status"])}{" · " + note if note else ""}</span></div>{splitbar(r["pair"])}</div>'
CSS = (f'.vis{{margin:14px 0 4px;justify-content:flex-start}}.box{{background:#fff;border:1px solid {LINE};border-radius:16px;padding:16px 20px;margin-top:10px}}'
       f'h5{{font-size:14px;font-weight:800;color:{MUTED};text-transform:uppercase;letter-spacing:.03em;margin:0 0 8px}}'
       f'.cmp .cr{{display:grid;grid-template-columns:150px 1fr;gap:10px;align-items:center;margin-top:8px}}.cr>span{{font-size:19px;font-weight:700;color:{INK}}}'
       f'.bl{{display:grid;grid-template-columns:150px 1fr 70px;gap:8px;align-items:center;margin:2px 0}}.bl em{{font-style:normal;font-size:14px;color:{MUTED}}}.bl .t{{height:14px;background:#F1EDE4;border-radius:3px;position:relative}}.bl .t i{{position:absolute;left:0;top:0;bottom:0;border-radius:3px}}.bl b{{font-size:16px;text-align:right;color:{INK};font-variant-numeric:tabular-nums}}'
       f'.pb{{display:flex;height:30px;border-radius:6px;overflow:hidden;position:relative}}.pb i{{font-style:normal;color:#fff;font-weight:800;font-size:15px;display:flex;align-items:center;padding:0 9px;white-space:nowrap;overflow:hidden}}.pb i:last-child{{justify-content:flex-end}}.pb u{{position:absolute;left:50%;top:-2px;bottom:-2px;border-left:2px dotted #fff}}'
       f'.sr{{margin-top:10px}}.sh{{display:flex;justify-content:space-between;align-items:baseline;margin-bottom:3px}}.sh b{{font-size:19px;color:{NAVY}}}.sh span{{font-size:14.5px;color:{MUTED};font-weight:600}}'
       f'.big{{display:flex;gap:12px;margin-top:10px}}.big div{{flex:1;background:#fff;border:1px solid {LINE};border-radius:14px;padding:10px 14px}}.big b{{display:block;font-size:34px;font-weight:800;color:{NAVY};line-height:1.05}}.big span{{font-size:15px;color:{INK}}}'
       f'.nt{{font-size:16px;color:{INK};line-height:1.35;margin-top:10px}}.nt b{{color:{NAVY}}}')
FINE = '<div class="fine">VEC count to 5:35 pm Monday. Projections: our model with the votes still to come, the registered how-to-vote cards and the VEC’s two-candidate counts so far. Estimates, not results.</div>'

# ---- h57 Narre Warren South
cnt, rest, n, tcp, part, P = split_counted('vic-narre-warren-south'); c = D['vic-narre-warren-south']
ids = c['tcp_pair']; nm = {k['candidate_id']: k['surname'] for k in c['candidates']}; tv = tcp[ids[0]] + tcp[ids[1]]
pst = next(x for x in part if 'postal' in x[0].lower())
vis = (f'<div class="box"><h5>First preferences: booths in the new count v the rest of the seat</h5>'
       + compare([cnt, rest], ['ALP', 'LIB', 'ONP', 'GRN'], [f'In the new count', 'Rest of the seat'], 32) +
       f'<div class="nt">The new count covers six election-day booths and an early-voting centre in full ({n:,} votes), but only <b>{pst[1]:,} of the {pst[2]:,}</b> postal votes counted so far.</div></div>'
       f'<div class="box"><h5>The VEC’s count so far, then our projection</h5>{splitbar([(nm[i], R["vic-narre-warren-south"]["pair"][0][1] if nm[i] == R["vic-narre-warren-south"]["pair"][0][0] else R["vic-narre-warren-south"]["pair"][1][1], round(100 * tcp[i] / tv, 1)) for i in sorted(ids, key=lambda i: -tcp[i])])}'
       f'<div style="height:10px"></div>{splitbar(R["vic-narre-warren-south"]["pair"])}</div>' + FINE)
card('h57_nws', 'Narre Warren South', 'Why is the new count kinder to Labor than the rest of the seat?',
     f'The booths in it have fewer One Nation voters (<b>{cnt["ONP"]:.1f}%</b> v {rest["ONP"]:.1f}%) and more Greens ({cnt["GRN"]:.1f}% v {rest["GRN"]:.1f}%), and most postals aren’t in it yet.',
     vis, 'Every booth, every count.', foot_a='Live at', h1=76, css=CSS + '.vis>*{zoom:1.32}')

# ---- h58 Labor's seats (Bonham's seven)
L7 = ['vic-broadmeadows', 'vic-st-albans', 'vic-laverton', 'vic-dandenong', 'vic-greenvale', 'vic-narre-warren-south', 'vic-thomastown']
wins = [c for c in L7 if R[c]['pair'][0][1] == 'ALP']
vis = (f'<div class="box"><h5>Seven Labor could credibly hold, on our projection</h5>' + ''.join(seatrow(c) for c in L7) + '</div>' + FINE)
card('h58_labor_seats', 'Labor’s last seats', 'Which seats can Labor still hold?',
     f'On our projection, <b>{len(wins)}</b>: Broadmeadows, St Albans, Laverton and Dandenong. Greenvale, Narre Warren South and Thomastown go Liberal.',
     vis, 'Every booth, every count.', foot_a='Live at', h1=76, css=CSS + '.vis>*{zoom:1.3}')

# ---- h59 Melbourne: the new count is postals only
cnt, rest, n, tcp, part, P = split_counted('vic-melbourne'); c = D['vic-melbourne']; ids = c['tcp_pair']; nm = {k['candidate_id']: k['surname'] for k in c['candidates']}; tv = tcp[ids[0]] + tcp[ids[1]]
vis = (f'<div class="box"><h5>First preferences: the postal votes in the new count v the rest of the seat</h5>'
       + compare([cnt, rest], ['GRN', 'LIB', 'ALP', 'VSP', 'ONP'], ['Postal votes', 'Rest of the seat'], 42) + '</div>'
       f'<div class="box"><h5>The VEC’s count so far ({tv:,} postal votes), then our projection</h5>{splitbar([(nm[i], "GRN" if nm[i] == "Sandell" else "LIB", round(100 * tcp[i] / tv, 1)) for i in sorted(ids, key=lambda i: -tcp[i])])}'
       f'<div style="height:10px"></div>{splitbar(R["vic-melbourne"]["pair"])}</div>' + FINE)
card('h59_melbourne', 'Melbourne', 'Why is Sandell only on 53%?',
     f'The VEC’s new Greens v Liberal count so far is <b>postal votes only</b>, and Melbourne’s postal voters lean Liberal: {cnt["LIB"]:.0f}% Liberal on first preferences, against {rest["LIB"]:.0f}% in the rest of the seat.',
     vis, 'Every booth, every count.', foot_a='Live at', h1=76, css=CSS + '.vis>*{zoom:1.36}')

# ---- h60 Greens: 8, and five more within 2.5 points
G8 = [c for c, r in R.items() if r['pair'][0][1] == 'GRN']; G8.sort(key=lambda c: -R[c]['pair'][0][2])
CL = [c for c, r in R.items() if r['pair'][1][1] == 'GRN' and r['pair'][1][2] >= 47.5]; CL.sort(key=lambda c: -R[c]['pair'][1][2])
g8 = ''.join(f'<div class="gw"><b>{R[c]["seat"]}</b><span>{R[c]["pair"][0][2]:.1f}</span></div>' for c in G8)
vis = (f'<div class="box"><h5>Greens ahead on our projection ({len(G8)})</h5><div class="gg">{g8}</div></div>'
       f'<div class="box"><h5>Within 2.5 points ({len(CL)})</h5>' + ''.join(seatrow(c) for c in CL) + '</div>' + FINE)
CSS60 = CSS + f'.gg{{display:grid;grid-template-columns:1fr 1fr;gap:6px 18px}}.gw{{display:flex;justify-content:space-between;font-size:18px;border-bottom:1px solid {LINE};padding:4px 0}}.gw b{{color:{C2["GRN"]}}}.gw span{{font-weight:700;color:{INK};font-variant-numeric:tabular-nums}}'
card('h60_greens_seats', 'Could the Greens get to 10?', 'How many seats are the Greens in the hunt for?',
     f'They lead in <b>{len(G8)}</b> on our projection, and trail by less than 2.5 points in {len(CL)} more: ' + ', '.join(R[c]['seat'] for c in CL) + '.',
     vis, 'Every booth, every count.', foot_a='Live at', h1=72, css=CSS60 + '.vis>*{zoom:1.12}')

# ---- h61 Melton
cnt, rest, n, tcp, part, P = split_counted('vic-melton'); c = D['vic-melton']; T = sum(k['fp_votes'] for k in c['candidates'])
seat = {}
for k in c['candidates']: seat[k['party']] = seat.get(k['party'], 0) + 100 * k['fp_votes'] / T
ids = c['tcp_pair']; nm = {k['candidate_id']: k['surname'] for k in c['candidates']}
# Katselis share on the fully counted booths
fullK = None
A = [i for i in ids if P[i] == 'ONP'][0]; B = [i for i in ids if P[i] == 'ALP'][0]; kk = nn = 0
for b in c['booths'].values():
    f = b.get('fp') or {}; Tb = sum(f.values()); t = b.get('tcp') or {}
    if A in t and abs(t[A] + t[B] - Tb) < 0.03 * Tb and Tb >= 50: kk += t[A]; nn += Tb
est = seat['ONP'] + 0.84 * seat['LIB'] + 0.13 * seat['GRN']
vis = (f'<div class="box"><h5>First preferences: the realigned booths v the whole seat</h5>'
       + compare([cnt, seat], ['ONP', 'LIB', 'ALP', 'GRN'], ['Realigned booths', 'Whole seat'], 36) + '</div>'
       f'<div class="big"><div><b>{100 * kk / nn:.0f}%</b><span>Katselis on the realigned booths, One Nation’s strongest</span></div><div><b>~84%</b><span>of Liberal preferences there go to One Nation; Greens’ and others’ barely</span></div><div><b>~{est:.0f}%</b><span>Katselis seat-wide with the same flows (roughly 51 to 57)</span></div></div>'
       '<div class="nt">The rest of Melton has more Liberal voters, whose preferences are the ones that do reach One Nation. On our projection Katselis drops out with three left (Bingham 34.8, Borg 33.1, Katselis 32.2), and Bingham wins.</div>' + FINE.replace('Projections:', '8 booths, rough estimates. Projections:'))
card('h61_melton', 'Melton’s flows', 'Are One Nation’s preferences too weak to win Melton?',
     f'On the 8 realigned booths, Katselis gets <b>{100 * kk / nn:.0f}%</b> from a {cnt["ONP"]:.0f}% primary. But those are One Nation’s best booths, and the rest of the seat has more Liberal voters.',
     vis, 'Every booth, every count.', foot_a='Live at', h1=76, css=CSS + '.vis>*{zoom:1.2}')
cards.done()
