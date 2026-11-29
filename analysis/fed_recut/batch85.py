"""Batch 85: h46 Footscray open ticket. 2022 Liberal preference split from the VEC's official distribution; 2026 Liberal split estimated
from the booths' two-candidate counts (Greens' gain minus assumed flows from Socialists 80-90%, One Nation 35-65%, others 50-70%)."""
import json, csv, collections, itertools, datetime as dt
import cards
from cards import card, NAVY, INK, MUTED, LINE, COL
E = '/tmp/claude-0/sp/eba/'
L = json.load(open(E + 'site/data/live/latest.json'))
TS = (dt.datetime.fromisoformat(L['fetched_at']) + dt.timedelta(hours=11)).strftime('%-I:%M %p %A').replace('AM', 'am').replace('PM', 'pm')
def est(cid):
    c = L['contests'][cid]; pty = {k['candidate_id']: k['party'] for k in c['candidates']}; inv = {}
    for k, v in pty.items(): inv.setdefault(v, k)
    G, A = inv['GRN'], inv['ALP']; grp = lambda p: p if p in ('LIB', 'VSP', 'ONP') else 'OTH'
    o = collections.Counter(); fG = tG = tA = 0
    for b in c['booths'].values():
        fp = b.get('fp') or {}; tcp = b.get('tcp') or {}
        if not fp or G not in tcp: continue
        for k, v in fp.items():
            if k not in (G, A): o[grp(pty[k])] += v
        fG += fp[G]; tG += tcp[G]; tA += tcp[A]
    fs = sorted(((tG - fG) - a * o['VSP'] - b_ * o['ONP'] - d * o['OTH']) / o['LIB'] for a, b_, d in itertools.product((0.8, 0.85, 0.9), (0.35, 0.5, 0.65), (0.5, 0.6, 0.7)))
    t = sum(k['fp_votes'] for k in c['candidates']); fp = collections.Counter()
    for k in c['candidates']: fp[pty[k['candidate_id']]] += k['fp_votes']
    return dict(mid=fs[len(fs) // 2], lo=fs[0], hi=fs[-1], lib=o['LIB'], margin=tG - tA, gshare=tG / (tG + tA), fp={p: 100 * v / t for p, v in fp.items()})
F, P = est('vic-footscray'), est('vic-pascoe-vale')
# 2022 official
K22 = {r['candidate_id']: r['party'] for r in csv.DictReader(open(E + 'data/vic2022/candidates.csv')) if r['contest_id'] == 'vic-footscray'}
fp22 = collections.Counter()
for r in csv.DictReader(open(E + 'data/vic2022/fp_votes.csv')):
    if r['candidate_id'] in K22: fp22[K22[r['candidate_id']]] += int(r['votes'] or 0)
t22 = sum(fp22.values()); fp22 = {p: 100 * v / t22 for p, v in fp22.items()}
dop = [r for r in csv.DictReader(open(E + 'data/vic2022/dop.csv')) if r['contest_id'] == 'vic-footscray']
libx = [r for r in dop if K22[r['candidate_id']] == 'LIB' and r['excluded'] == '1'][0]['count_no']
mv = {K22[r['candidate_id']]: int(r['transfer']) for r in dop if r['count_no'] == libx and int(r['transfer']) > 0}
L22 = mv['GRN'] / (mv['GRN'] + mv['ALP'])
need = 1 - (F['mid'] - F['margin'] / (2 * F['lib']))   # Labor share of Liberal preferences needed to flip, at the central estimate
print('2022 Lib->GRN', round(L22, 3), mv, 'F', {k: (round(v, 3) if isinstance(v, float) else v) for k, v in F.items() if k != 'fp'}, 'P', round(P['mid'], 2), round(P['lo'], 2), round(P['hi'], 2), round(P['gshare'], 3), 'need', round(need, 3))

PREC = {}
for e in ['vic2014', 'vic2018', 'vic2022']:
    KK = {r['candidate_id']: (r['contest_id'], r['party']) for r in csv.DictReader(open(E + f'data/{e}/candidates.csv'))}
    by = collections.defaultdict(list)
    for r in csv.DictReader(open(E + f'data/{e}/dop.csv')): by[r['contest_id']].append(r)
    for cid, rows in by.items():
        for n in sorted({int(r['count_no']) for r in rows}):
            rs = [r for r in rows if int(r['count_no']) == n]
            if not any(r['excluded'] == '1' and KK[r['candidate_id']][1] in ('LIB', 'NAT') for r in rs): continue
            mv2 = {KK[r['candidate_id']][1]: int(r['transfer']) for r in rs if int(r['transfer']) > 0}
            left2 = {KK[r['candidate_id']][1] for r in rs if r['excluded'] != '1' and float(r['progressive_total'] or 0) > 0}
            if 'GRN' in mv2 and 'ALP' in mv2 and left2 <= {'GRN', 'ALP'} and mv2['GRN'] + mv2['ALP'] > 2000:
                PREC.setdefault(e, []).append((cid.replace('vic-', '').replace('-', ' ').title(), mv2['GRN'] / (mv2['GRN'] + mv2['ALP'])))
print({e: [(n, round(g, 2)) for n, g in v] for e, v in PREC.items()})
def strip():
    W, H, L0, R0 = 420, 124, 46, 14; fx = lambda v: L0 + (W - L0 - R0) * v
    g = ''.join(f'<line x1="{fx(t / 100):.1f}" x2="{fx(t / 100):.1f}" y1="4" y2="{H - 18}" stroke="{"#CFC8BA" if t == 50 else "#F1EDE4"}"/><text x="{fx(t / 100):.1f}" y="{H - 4}" font-size="11" fill="{MUTED}" text-anchor="middle">{t}%</text>' for t in (0, 25, 50, 75, 100))
    for i, e in enumerate(['vic2014', 'vic2018', 'vic2022']):
        y = 16 + i * 26; g += f'<text x="0" y="{y + 4}" font-size="13" font-weight="700" fill="{INK}">{e[3:]}</text>'
        g += ''.join(f'<circle cx="{fx(v):.1f}" cy="{y}" r="6" fill="{COL["GRN"]}" fill-opacity=".55" stroke="#fff" stroke-width="1"/>' for _, v in PREC.get(e, []))
    y = 16 + 3 * 26; g += f'<text x="0" y="{y + 4}" font-size="13" font-weight="700" fill="{NAVY}">2026</text><circle cx="{fx(F["mid"]):.1f}" cy="{y}" r="7" fill="{NAVY}"/><text x="{fx(F["mid"]) + 11:.1f}" y="{y + 4}" font-size="12" font-weight="700" fill="{NAVY}">Footscray (est.)</text>'
    return f'<svg viewBox="0 0 {W} {H}" width="100%">{g}</svg>'
# left: first preferences 2022 v 2026
ORD = [('ALP', 'Labor'), ('GRN', 'Greens'), ('VSP', 'Socialists'), ('LIB', 'Liberal'), ('ONP', 'One Nation')]
C2 = dict(COL); C2['VSP'] = '#141414'
mx = 46
def fv(p, y): v = (fp22 if y == 22 else F['fp']).get(p, 0); return v
fpb = ''.join(f'<div class="fr"><span>{nm}</span>'
              f'<div class="frr"><div class="tk"><i style="width:{100 * fv(p, 22) / mx:.1f}%;background:{C2[p]};opacity:.3"></i></div><em>{(f"{fv(p, 22):.0f}%" if fv(p, 22) > 0 else "didn’t run")}</em></div>'
              f'<div class="frr"><div class="tk"><i style="width:{100 * fv(p, 26) / mx:.1f}%;background:{C2[p]}"></i></div><em><b>{fv(p, 26):.0f}%</b> {("+" if fv(p, 26) - fv(p, 22) >= 0 else "−")}{abs(fv(p, 26) - fv(p, 22)):.0f}</em></div></div>' for p, nm in ORD)
left = (f'<div class="pn"><div class="ct">First preferences in Footscray<span>pale 2022, solid 2026 so far</span></div>{fpb}'
        f'<div class="nt">Labor\'s primary halved. The Greens rose just {F["fp"]["GRN"] - fp22["GRN"]:.0f} points; the Socialists and One Nation took much of the rest.</div>'
        f'<div class="pv"><b>Past Labor v Greens contests</b><span>Liberal preferences to the Greens; each dot an inner-city seat</span>{strip()}</div></div>')
def split(label, sub, g, lo=None, hi=None, tag=''):
    w = f'<div class="sp"><div class="sl"><b>{label}</b><span>{sub}</span></div><div class="sb"><i style="width:{100 * g:.1f}%;background:{COL["GRN"]}"></i><i style="width:{100 * (1 - g):.1f}%;background:{COL["ALP"]}"></i>'
    w += f'<em class="g">{100 * g:.0f}% Greens{tag}</em><em class="lb">{100 * (1 - g):.0f}% Labor</em></div>'
    if lo is not None: w += f'<div class="rg"><u style="left:{100 * max(0, lo):.1f}%;width:{100 * (min(1, hi) - max(0, lo)):.1f}%"></u><small style="left:{100 * max(0, lo):.1f}%">range {100 * lo:.0f}–{100 * hi:.0f}% Greens</small></div>'
    w += '</div>'
    return w
right = (f'<div class="pn"><div class="ct">Where Liberal preferences went<span>Greens v Labor, share of the Liberal vote</span></div>'
         + split('Footscray 2022', 'Liberal card put the Greens ahead of Labor', L22, tag='')
         + split('Footscray 2026', 'open ticket (estimate)', F['mid'], F['lo'], F['hi'], ' (est.)')
         + split('Pascoe Vale 2026', 'Liberal card reported to favour Labor (estimate)', P['mid'], P['lo'], P['hi'], ' (est.)')
         + f'<div class="nt"><b>To win Footscray, Labor needed nearly all of them:</b> the Greens lead by {F["margin"]:,} votes on {F["lib"]:,} Liberal votes. In Pascoe Vale the card likely pulled preferences toward Labor, and the Greens won anyway, {100 * P["gshare"]:.0f}–{100 - 100 * P["gshare"]:.0f}.</div></div>')
vis = (f'<div class="row2">{left}{right}</div>'
       f'<div class="fine">VEC count to {TS}. 2022 from the VEC\'s distribution of preferences. 2026 estimated from booth two-candidate counts, assuming 80–90% of Socialist, 35–65% of One Nation and 50–70% of other preferences go Green.</div>')
CSS = (f'.vis{{margin:14px 0 8px;justify-content:flex-start}}.row2{{display:flex;gap:12px}}.pn{{flex:1;background:#fff;border:1px solid {LINE};border-radius:18px;padding:14px 18px 12px;min-width:0}}'
       f'.ct{{font-size:19px;font-weight:800;color:{NAVY}}}.ct span{{display:block;font-weight:500;color:{MUTED};font-size:13.5px;margin-top:2px}}'
       f'.fr{{margin-top:7px}}.fr span{{display:block;font-size:15px;font-weight:700;color:{INK};margin-bottom:2px}}.frr{{display:grid;grid-template-columns:1fr 92px;align-items:center;gap:8px;margin-top:3px}}'
       f'.tk{{position:relative;height:14px}}.tk i{{position:absolute;left:0;top:0;bottom:0;border-radius:3px}}.frr em{{font-style:normal;font-size:13px;color:{MUTED};text-align:right;white-space:nowrap}}.frr em b{{color:{INK};font-size:14px}}'
       f'.nt{{font-size:15px;color:{INK};line-height:1.4;margin-top:14px;padding-top:10px;border-top:1px solid {LINE}}}.nt b{{color:{NAVY}}}'
       f'.pv{{margin-top:12px;padding-top:10px;border-top:1px solid {LINE}}}.pv b{{display:block;font-size:15px;color:{NAVY}}}.pv span{{font-size:12.5px;color:{MUTED}}}.sp{{margin-top:12px}}.sl b{{font-size:16px;color:{NAVY};display:block}}.sl span{{font-size:13px;color:{MUTED}}}'
       f'.sb{{position:relative;display:flex;height:30px;border-radius:5px;overflow:visible;margin-top:6px}}.sb i{{height:100%}}.sb i:first-child{{border-radius:5px 0 0 5px}}.sb i:nth-child(2){{border-radius:0 5px 5px 0}}'
       f'.rg{{position:relative;height:26px;margin-top:6px}}.rg u{{position:absolute;top:5px;height:0;border-top:2px solid {NAVY}}}.rg u::before,.rg u::after{{content:"";position:absolute;top:-6px;height:10px;border-left:2px solid {NAVY}}}.rg u::before{{left:0}}.rg u::after{{right:0}}'
       f'.rg small{{position:absolute;top:9px;font-size:12px;color:{MUTED};white-space:nowrap}}'
       f'.sb em{{position:absolute;top:6px;font-style:normal;font-size:14px;font-weight:800;color:#fff}}.sb em.g{{left:10px}}.sb em.lb{{right:10px}}')
card('h46_footscray_ticket', 'Did the open ticket decide Footscray?', 'The Liberals ran an open ticket in Footscray. Did it hand the seat to the Greens?',
     'Probably not. Liberal voters split as they did in 2022, when their card put the Greens ahead of Labor. Labor\'s falling primary did the work.',
     vis, 'Every booth, every seat.', foot_a='Live at', h1=58, css=CSS)
cards.done()
alt = (f'Election Booth Atlas card titled "Did the open ticket decide Footscray?" The Liberals didn\'t recommend preferences in Footscray this time; probably not decisive. '
       f'Left, Footscray first preferences 2022 v 2026 so far: ' + ', '.join(f'{nm} {fp22.get(p, 0):.0f}% to {F["fp"].get(p, 0):.0f}%' for p, nm in ORD) + '. '
       f'Right, where Liberal preferences went between the Greens and Labor: Footscray 2022, when the Liberal card put the Greens ahead of Labor, {100 * L22:.0f}% Greens (VEC distribution of preferences); '
       f'Footscray 2026, open ticket, about {100 * F["mid"]:.0f}% Greens (estimate, range {100 * F["lo"]:.0f} to {100 * F["hi"]:.0f}%); Pascoe Vale 2026, Liberal card reported to favour Labor, about {100 * P["mid"]:.0f}% Greens (estimate, range {100 * P["lo"]:.0f} to {100 * P["hi"]:.0f}%). '
       f'To win Footscray, Labor needed nearly all Liberal preferences: the Greens lead by {F["margin"]:,} votes on {F["lib"]:,} Liberal votes. In Pascoe Vale the Greens won anyway, {100 * P["gshare"]:.0f} to {100 - 100 * P["gshare"]:.0f}. '
       + 'Past Labor v Greens contests, Liberal preferences to the Greens by inner-city seat: ' + '; '.join(f'{e[3:]} ' + ', '.join(f'{n} {100 * g:.0f}%' for n, g in PREC[e]) for e in ['vic2014', 'vic2018', 'vic2022']) + '. '
       f'2026 splits estimated from booth two-candidate counts with assumed flows for other parties.')
alt_x = (f'Card: "Did the open ticket decide Footscray?" Probably not. Liberal preferences went {100 * L22:.0f}% Greens in 2022, when the Liberal card put the Greens ahead of Labor (VEC count), and about {100 * F["mid"]:.0f}% this year with an open ticket (estimate, range {100 * F["lo"]:.0f}-{100 * F["hi"]:.0f}%). '
         f'Labor\'s primary fell from {fp22["ALP"]:.0f}% to {F["fp"]["ALP"]:.0f}%; Greens {fp22["GRN"]:.0f}% to {F["fp"]["GRN"]:.0f}%. To win, Labor needed nearly all Liberal preferences (Greens lead {F["margin"]:,} on {F["lib"]:,} Liberal votes). '
         f'Pascoe Vale, with a card reported to favour Labor: about {100 * P["mid"]:.0f}% Greens (estimate); the Greens won anyway. Past inner-city Labor v Greens contests: ' + ', '.join(f'{e[3:]} {100 * min(g for _, g in PREC[e]):.0f}-{100 * max(g for _, g in PREC[e]):.0f}%' for e in ['vic2014', 'vic2018', 'vic2022']) + ' of Liberal preferences to the Greens.')
json.dump(dict(alt=alt, alt_x=alt_x, L22=L22, F={k: v for k, v in F.items() if k != 'fp'}, P={k: v for k, v in P.items() if k != 'fp'}), open('h46.json', 'w')); print(len(alt), len(alt_x))
