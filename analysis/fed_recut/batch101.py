"""Batch 101: h64 Greens v One Nation, where the votes are. Seat first preferences (VEC count to 5:35 pm Monday, latest_0635.json),
seats led on first preferences, seats ahead on our projection (rows_0635.json)."""
import json
import cards
from cards import card, vicmap, NAVY, INK, MUTED, LINE, COL
D = json.load(open('/tmp/claude-0/sp/latest_0635.json'))['contests']; R = {r['cid']: r for r in json.load(open('/tmp/claude-0/sp/rows_0635.json'))}
sh = {}; tot = {}; T = 0; lead = {'ONP': 0, 'GRN': 0}; proj = {'ONP': 0, 'GRN': 0}
for cid, c in D.items():
    t = sum(k['fp_votes'] for k in c['candidates']); T += t
    for p in ('ONP', 'GRN'):
        v = sum(k['fp_votes'] for k in c['candidates'] if k['party'] == p); sh[(p, cid)] = 100 * v / t; tot[p] = tot.get(p, 0) + v
    top = max(c['candidates'], key=lambda k: k['fp_votes'])['party']
    if top in lead: lead[top] += 1
    w = R[cid]['pair'][0][1]
    if w in proj: proj[w] += 1
BINS = {'ONP': ['#FBE7D3', '#F6C08E', '#EF9446', '#D96A0F', '#9C4A06'], 'GRN': ['#E1F2E4', '#A9DBB2', '#62B874', '#2E9E4F', '#1A6B33']}
EDGES = [10, 20, 30, 40]
def col(p, v): return BINS[p][sum(v >= e for e in EDGES)]
def panel(p, name):
    fill = {cid: col(p, sh[(p, cid)]) for cid in D}
    m = vicmap(fill, W=860, inset_w=330, shift=70)
    many = sum(1 for cid in D if sh[(p, cid)] >= 20); big = sum(1 for cid in D if sh[(p, cid)] >= 30)
    return (f'<div class="pn"><h3 style="color:{COL[p]}">{name}</h3>'
            f'<div class="st"><div><b>{100 * tot[p] / T:.1f}%</b><span>of first preferences</span></div><div><b>{many}</b><span>seats above 20%</span></div><div><b>{big}</b><span>seats above 30%</span></div></div><div class="pj">Ahead after preferences on our projection: <b>{proj[p]}</b> seat{'s' if proj[p] != 1 else ''}</div>'
            f'<div class="mp">{m}</div><div class="lg">' + ''.join(f'<span><i style="background:{c}"></i>{lab}</span>' for c, lab in zip(BINS[p], ['<10%', '10–20', '20–30', '30–40', '40%+'])) + '</div></div>')
LC = {'COAL': 16, 'ONP': 9, 'ALP': 7, 'GRN': 7, 'VSP': 1}
grp = lambda p: 'COAL' if p in ('LIB', 'NAT') else p
fpall = {}
for cid, c in D.items():
    for k in c['candidates']: g = grp(k['party']); fpall[g] = fpall.get(g, 0) + k['fp_votes']
la = {}
for cid in D:
    w = grp(R[cid]['pair'][0][1]); la[w] = la.get(w, 0) + 1
ORDER = ['COAL', 'ONP', 'ALP', 'GRN', 'VSP']; SC = dict(COL); SC['COAL'] = COL['LIB']; SC['OTH'] = '#C9C2B4'
AB = {'COAL': 'Coalition', 'ONP': 'One Nation', 'ALP': 'Labor', 'GRN': 'Greens', 'VSP': 'Soc', 'OTH': 'Other'}
def sbar(vals, total, fmt, mn=3.2):
    segs = [(p, vals.get(p, 0)) for p in ORDER]; rest = total - sum(v for _, v in segs)
    if rest > 0.001: segs.append(('OTH', rest))
    h = ''
    for p, v in segs:
        if v <= 0: continue
        w = 100 * v / total; lab = f'{AB[p]} {fmt(v)}' if w > 13 else (fmt(v) if w > mn else '')
        h += f'<i style="width:{w:.2f}%;background:{SC[p]}">{lab}</i>'
    return f'<div class="sb">{h}</div>'
bars = ('<div class="hb"><h5>Votes and seats</h5>'
        f'<div class="br"><span>First preferences<em>lower house, statewide</em></span>{sbar({p: 100 * fpall[p] / sum(fpall.values()) for p in ORDER}, 100, lambda v: f"{v:.1f}%", 5.5)}</div>'
        f'<div class="br"><span>Lower house<em>preferential, 88 seats</em></span>{sbar(la, 88, lambda v: f"{v:.0f}")}</div>'
        f'<div class="br"><span>Upper house<em>proportional, 40 seats</em></span>{sbar(LC, 40, lambda v: f"{v:.0f}")}</div>'
        '<div class="hn">Lower house: one MP per seat, decided by preferences, so a vote spread thinly wins little. Upper house: five MPs per region, elected roughly in proportion to the vote (our rough read, on first preferences with about a quarter counted).</div></div>')
vis = (f'<div class="two">{panel("ONP", "One Nation")}{panel("GRN", "Greens")}</div>'
       + bars +
       '<div class="fine">VEC count to 5:35 pm Monday. Maps: seats shaded by each party’s first-preference share. Lower house seats: our projection, with the votes still to come, the registered how-to-vote cards and the VEC’s two-candidate counts so far. Estimates, not results.</div>')
CSS = (f'.vis{{margin:10px 0 4px;justify-content:flex-start}}.two{{display:grid;grid-template-columns:1fr 1fr;gap:14px}}.pn{{background:#fff;border:1px solid {LINE};border-radius:16px;padding:12px 14px}}'
       f'.pn h3{{font-size:28px;font-weight:800}}.st{{display:grid;grid-template-columns:1fr 1fr 1fr;gap:6px;margin:6px 0 4px}}.st b{{display:block;font-size:28px;font-weight:800;color:{INK};line-height:1}}.st span{{font-size:12.5px;color:{MUTED};line-height:1.15;display:block;margin-top:2px}}'
       f'.mp svg{{width:100%!important;height:auto!important}}.lg{{display:flex;gap:8px;flex-wrap:wrap;font-size:12.5px;color:{INK};margin-top:4px}}.lg i{{display:inline-block;width:14px;height:11px;border-radius:2px;margin-right:4px;vertical-align:-1px}}'
       f'.pj{{font-size:15px;color:{INK};margin:2px 0 4px}}.pj b{{color:{NAVY};font-size:17px}}.nt{{font-size:17px;color:{INK};line-height:1.35;margin-top:8px}}.hb{{background:#fff;border:1px solid {LINE};border-radius:16px;padding:10px 16px;margin-top:10px}}.hb h5{{font-size:13px;font-weight:800;color:{MUTED};text-transform:uppercase;letter-spacing:.03em;margin:0 0 4px}}'
       f'.br{{display:grid;grid-template-columns:190px 1fr;gap:10px;align-items:center;margin-top:6px}}.br>span{{font-size:16px;font-weight:800;color:{INK};line-height:1.1}}.br em{{display:block;font-style:normal;font-size:12.5px;font-weight:500;color:{MUTED}}}'
       f'.sb{{display:flex;height:30px;border-radius:6px;overflow:hidden}}.sb i{{font-style:normal;color:#fff;font-weight:800;font-size:13px;display:flex;align-items:center;justify-content:center;white-space:nowrap;overflow:hidden;border-right:2px solid #fff}}.hn{{font-size:13.5px;color:{MUTED};margin-top:8px;line-height:1.3}}')
card('h64_on_v_greens', 'Spread v concentrated', 'Why does One Nation have more votes but fewer seats than the Greens?',
     f'One Nation won <b>{100 * tot["ONP"] / T:.1f}%</b> of first preferences and is ahead in {proj["ONP"]} seat on our projection. The Greens won {100 * tot["GRN"] / T:.1f}% and are ahead in <b>{proj["GRN"]}</b>.',
     vis, 'Every booth, every count.', foot_a='Live at', h1=74, css=CSS)
cards.done()
print({p:(sum(1 for cid in D if sh[(p,cid)]>=20),sum(1 for cid in D if sh[(p,cid)]>=30)) for p in ('ONP','GRN')}, lead, proj, {p: round(100 * tot[p] / T, 1) for p in tot}, {p: sum(1 for cid in D if sh[(p, cid)] >= 20) for p in ('ONP', 'GRN')})
