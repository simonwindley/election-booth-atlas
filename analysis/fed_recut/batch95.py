"""Batch 95: h56 two seats on the move (Melton, Albert Park). VEC count to 5:17 pm Monday 30 Nov (latest_0617.json); projections with the refit
calibration (calib_2026.json from calib_0617); Melton's three-left totals and the three possible final twos from mel.json."""
import json, gzip, math
import cards
from cards import card, seatmap, NAVY, INK, MUTED, LINE, COL
L = json.load(open('/tmp/claude-0/sp/latest_0617.json'))['contests']
M = json.load(open('/tmp/claude-0/sp/mel.json'))
G = json.load(gzip.open('/tmp/claude-0/sp/eba/site/data/booths.json.gz')); GC = G['cols']
B26 = json.load(open('/tmp/claude-0/sp/eba/site/data/booth_geo_2026.json'))['booths']
C2 = dict(COL); C2['OTH'] = '#8C7B6B'
NM = {'LIB': 'Liberal', 'NAT': 'Nationals', 'ALP': 'Labor', 'GRN': 'Greens', 'ONP': 'One Nation', 'IND': 'Independent'}
def dots(cid):
    c = L[cid]; P = {k['candidate_id']: k for k in c['candidates']}; geo = {}
    for r in G['rows']:
        d = dict(zip(GC, r))
        if d['contest_id'] == cid and d['lat']: geo.setdefault(d['booth_id'], [d['lon'], d['lat']])
    for k, v in B26.items():
        if k.startswith(cid + '-') and k not in geo: geo[k] = [v[1], v[0]]
    out = []
    for bid, b in c['booths'].items():
        t = sum((b.get('fp') or {}).values())
        if b['type'] != 'ordinary' or t < 50 or bid not in geo: continue
        w = max(b['fp'].items(), key=lambda x: x[1])[0]; out.append((geo[bid][0], geo[bid][1], C2.get(P[w]['party'], '#888'), 2.6 + math.sqrt(t) / 9))
    return out
def fpbars(cid, n=4):
    fp = M[cid]['fp'][:n]; mx = fp[0][2]
    return ''.join(f'<div class="fr"><span>{s} <em>{NM.get(p, p)}</em></span><div class="ln"><div class="t"><i style="width:{100 * v / mx:.0f}%;background:{C2.get(p, "#888")}"></i></div><b>{v:.1f}%</b></div></div>' for s, p, v in fp)
def pb(pair):
    (a, pa, sa), (bb, pbb, sb) = pair
    return f'<div class="pb"><i style="width:{sa}%;background:{C2.get(pa)}">{a} {sa:.1f}</i><i style="width:{sb}%;background:{C2.get(pbb)}">{sb:.1f} {bb}</i><u></u></div>'
def head(cid, sub):
    return f'<div class="hd"><b>{M[cid]["name"]}</b><span>{sub}</span></div>'
mel = M['vic-melton']; ap = M['vic-albert-park']
# Melton: three left, then each possible final two
three = sorted(mel['three'], key=lambda x: -x[1]); party = {s: p for s, p, v in mel['fp']}
th = ''.join(f'<div class="fr"><span>{s} <em>{NM[party[s]]}</em></span><div class="ln"><div class="t"><i style="width:{100 * v / 40:.0f}%;background:{C2[party[s]]}"></i></div><b>{v:.1f}%</b></div></div>' for s, v, _ in three)
sc = {frozenset(x[0] for x in pr): pr for pr in mel['scen']}
outc = [('Katselis', 'Bingham v Borg'), ('Borg', 'Bingham v Katselis'), ('Bingham', 'Katselis v Borg')]
rows = ''
for out, lab in outc:
    pr = next(v for k, v in sc.items() if out not in k)
    rows += f'<div class="oc"><span>If <b>{out}</b> is knocked out</span>{pb(pr)}</div>'
melP = (f'<div class="pn">{head("vic-melton", "Held by Labor · in doubt")}'
        f'<div class="top"><div class="mp">{seatmap("vic_la_2022", "vic-melton", dots("vic-melton"), (), W=200, H=200, pad=8)}</div><div class="fp"><h5>First preferences so far</h5>{fpbars("vic-melton")}</div></div>'
        f'<h5>Three left, on our projection</h5>{th}'
        f'<div class="tz">Three candidates within <b>3 points</b> for two places. On our projection Katselis drops out, <b>{three[1][1] - three[2][1]:.1f} points</b> behind Borg. Whoever goes decides it:</div>{rows}'
        f'<div class="nt">The VEC is counting Katselis v Borg: Katselis <b>{mel["vec"][0][2]:.0f}–{mel["vec"][1][2]:.0f}</b> on {mel["vecTv"]:,} votes so far.</div></div>')
apP = (f'<div class="pn">{head("vic-albert-park", "Held by Labor · in doubt")}'
       f'<div class="top"><div class="mp">{seatmap("vic_la_2022", "vic-albert-park", dots("vic-albert-park"), (), W=200, H=200, pad=8)}</div><div class="fp"><h5>First preferences so far</h5>{fpbars("vic-albert-park")}</div></div>'
       f'<h5>The VEC’s new count, Greens v Liberal</h5>{pb([(a, p, s) for a, p, s in ap["vec"]])}'
       f'<div class="tz">Semmens leads on the first <b>{ap["vecTv"]:,}</b> votes. On those same booths our model had the Greens <b>{ap["hybrid"]["corr"]:.1f} points</b> lower, so the projection has moved their way.</div>'
       f'<h5>Our projection after preferences</h5>{pb(ap["proj"])}<div class="nt">With about {round(ap["hybrid"]["rest"], -3):,} votes still to split. On Sunday: Cook 54.5.</div></div>')
vis = (f'<div class="grid">{melP}{apP}</div>'
       '<div class="fine">VEC count to 5:17 pm Monday. Maps: who topped each election-day booth. Projections: our model with the votes still to come, the registered how-to-vote cards and the VEC’s two-candidate counts so far. Estimates, not results.</div>')
CSS = (f'.vis{{margin:12px 0 4px;justify-content:flex-start}}.grid{{display:grid;grid-template-columns:1fr 1fr;gap:14px}}'
       f'.pn{{background:#fff;border:1px solid {LINE};border-radius:16px;padding:13px 15px 13px}}.hd b{{display:block;font-size:28px;color:{NAVY};font-weight:800}}.hd span{{font-size:14.5px;color:{MUTED};font-weight:600}}'
       f'.top{{display:flex;gap:12px;margin-top:6px;align-items:center}}.mp{{flex:0 0 140px}}.mp svg{{width:140px!important;height:140px!important}}.fp{{flex:1;min-width:0}}'
       f'h5{{font-size:12.5px;font-weight:800;color:{MUTED};text-transform:uppercase;letter-spacing:.03em;margin:10px 0 4px}}.fp h5{{margin-top:0}}'
       f'.fr{{margin-top:3px}}.fr span{{display:block;font-size:14px;font-weight:700;color:{INK};white-space:nowrap;overflow:hidden;text-overflow:ellipsis}}.fr em{{font-style:normal;font-weight:500;color:{MUTED}}}'
       f'.ln{{display:flex;gap:6px;align-items:center}}.fr .t{{flex:1;height:11px;background:#F4F1EA;border-radius:3px;position:relative}}.fr .t i{{position:absolute;left:0;top:0;bottom:0;border-radius:3px}}.fr b{{flex:0 0 52px;text-align:right;font-size:14px;color:{INK};font-variant-numeric:tabular-nums}}'
       f'.tz{{font-size:15.5px;line-height:1.35;color:{INK};margin:9px 0 6px}}.tz b,.nt b{{color:{NAVY}}}.nt{{font-size:13.5px;color:{MUTED};margin-top:7px;line-height:1.3}}'
       f'.oc{{margin-top:6px}}.oc span{{display:block;font-size:13.5px;color:{INK};margin-bottom:2px}}'
       f'.pb{{display:flex;height:24px;border-radius:5px;overflow:hidden;position:relative}}.pb i{{font-style:normal;color:#fff;font-weight:800;font-size:12.5px;display:flex;align-items:center;padding:0 7px;white-space:nowrap;overflow:hidden}}.pb i:last-child{{justify-content:flex-end}}.pb u{{position:absolute;left:50%;top:-2px;bottom:-2px;border-left:2px dotted #fff}}')
card('h56_two_seats', 'Two seats on the move', 'What changed in Monday’s count?',
     'Melton is a three-way fight for two places, and One Nation wins only if the Liberal drops out. In Albert Park, the Greens lead the VEC’s new count.',
     vis, 'Every booth, every count.', foot_a='Live at', h1=76, css=CSS)
cards.done()
