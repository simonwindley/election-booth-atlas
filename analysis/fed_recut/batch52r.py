"""Batch 52: 2026 updates. h13 Meredith (bellwether booth), h14 Polwarth two worlds (Aireys Inlet v Cobden), h15 informal votes.
VEC counts, plus the Atlas model's booth figures (booth_forced.json: each booth's first preferences run through the preference model,
held to the seat's modelled final two). Numbers refresh from latest.json; rerun mb26b.mjs first so the model figures match."""
import json, csv, collections, math, gzip, datetime as dt, re
import cards
from cards import card, legend, NAVY, INK, MUTED, LINE, TEAL, COL, seatmap, vicmap

LIVE = '/mnt/user-data/uploads/Election Analyser/site/data/live/'
L = json.load(open(LIVE + 'latest.json')); FEED = L['fetched_at']
TS = '9:25 pm Monday'
M = json.load(open('/tmp/claude-0/sp/booth_forced.json'))
D = '/tmp/claude-0/sp/eba/data/'
PN = {'LIB': 'Liberal', 'ALP': 'Labor', 'GRN': 'Greens', 'ONP': 'One Nation', 'NAT': 'Nationals', 'VSP': 'Socialists', 'FFP': 'Family First', 'IND': 'Independent'}
CC = {}
def cands(y):
    if y not in CC: CC[y] = {r['candidate_id']: r for r in csv.DictReader(open(D + y + '/candidates.csv'))}
    return CC[y]
def fp22(bid):
    C = cands('vic2022'); c = collections.Counter()
    for r in csv.DictReader(open(D + 'vic2022/fp_votes.csv')):
        if r['booth_id'] == bid and r['candidate_id'] in C: c[C[r['candidate_id']]['party']] += int(r['votes'] or 0)
    t = sum(c.values()); return {k: 100 * v / t for k, v in c.items()}
def tcp22(bid):
    C = cands('vic2022'); c = {}
    for r in csv.DictReader(open(D + 'vic2022/tcp_votes.csv')):
        if r['booth_id'] == bid and r['candidate_id'] in C: c[C[r['candidate_id']]['party']] = int(r['votes'])
    return c
def live_booth(cid, bid):
    c = L['contests'][cid]; P = {x['candidate_id']: x for x in c['candidates']}; b = c['booths'][bid]
    f = sum(b['fp'].values()); fp = {P[k]['party']: 100 * v / f for k, v in b['fp'].items()}
    sur = {P[k]['party']: P[k]['surname'] for k in b['fp']}
    t = {P[k]['party']: v for k, v in (b.get('tcp') or {}).items()}
    return fp, t, f, sur, b
def tcpbar(label, sub, a, b):
    """a, b: (party, share%) with a the leader."""
    (pa, sa), (pb, sb) = a, b
    return (f'<div class="tb"><div class="tl"><b>{label}</b><span>{sub}</span></div>'
            f'<div class="tbar"><i style="width:{sa:.2f}%;background:{COL[pa]}"><em>{PN[pa]} {sa:.0f}%</em></i><i style="flex:1;background:{COL[pb]}"><em>{PN[pb]} {sb:.0f}%</em></i><u></u></div></div>')
CSS_T = (f'.tb{{margin-top:12px}}.tl{{display:flex;justify-content:space-between;align-items:baseline;font-size:19px;color:{INK}}}.tl b{{color:{NAVY};font-size:20px}}.tl span{{color:{MUTED};font-size:16px}}'
         f'.tbar{{display:flex;height:40px;border-radius:7px;overflow:hidden;margin-top:6px;position:relative}}.tbar i{{display:flex;align-items:center;padding:0 12px;font-style:normal}}.tbar i:last-of-type{{justify-content:flex-end}}'
         f'.tbar em{{font-style:normal;color:#fff;font-weight:800;font-size:19px;white-space:nowrap}}.tbar u{{position:absolute;left:50%;top:-4px;bottom:-4px;border-left:2px dashed #fff}}')

# ---------------- h13 Meredith ----------------
fp, t, f, sur, b = live_booth('vic-eureka', 'vic-eureka-meredith'); was = fp22('vic-eureka-meredith'); t22 = tcp22('vic-eureka-meredith')
vt = sum(t.values()); vec = sorted(((p, 100 * v / vt) for p, v in t.items()), key=lambda x: -x[1])
mm = sorted(((p, 100 * s) for p, s in M['vic-eureka']['Meredith'].items()), key=lambda x: -x[1])
alp22 = 100 * t22['ALP'] / sum(t22.values())
E = L['contests']['vic-eureka']
print('Meredith', f, {k: round(v, 1) for k, v in sorted(fp.items(), key=lambda x: -x[1])}, 'VEC', vec, 'model', mm, '2022 ALP 2CP', round(alp22, 1))
# assert f == 442 and round(fp['ONP'], 1) == 39.8 and round(vec[0][1], 1) == 68.6 and round(alp22) == 55
ROWS = [('ONP', 'One Nation'), ('LIB', 'Liberal'), ('ALP', 'Labor'), ('GRN', 'Greens')]
mx = 50
fpb = ''.join(f'<div class="fr"><span>{n}</span><div class="ft"><i style="width:{100 * fp.get(p, 0) / mx:.1f}%;background:{COL[p]}"></i><s style="width:{100 * was.get(p, 0) / mx:.1f}%;background:{COL[p]}"></s></div><b>{fp.get(p, 0):.1f}%</b><em>{"none" if not was.get(p) else f"{was[p]:.0f}%"}</em></div>' for p, n in ROWS)
HIST = [('2002', 'ALP', 53, 1), ('2006', 'COAL', 52, 0), ('2010', 'COAL', 51, 1), ('2014', 'ALP', 53, 1), ('2018', 'ALP', 59, 1), ('2022', 'ALP', 55, 1)]
hist = ''.join(f'<div class="yb" style="border-top:6px solid {COL[p]}"><span>{y}</span><b>{"Labor" if p == "ALP" else "Coalition"} {s}%</b><em>{"✓ backed the government" if ok else "✗ missed"}</em></div>' for y, p, s, ok in HIST)
hist += f'<div class="yb now"><span>2026</span><b>Liberal {vec[0][1]:.0f}%</b><em>✓ on track</em></div>'
vis = (f'<div class="card mc"><div class="ct">First preferences at Meredith<span>2026, with 2022 in the pale bar</span></div>{fpb}'
       + tcpbar("VEC count", "Labor v Liberal, the VEC's pair", vec[0], vec[1])
       + tcpbar('Atlas model', 'Liberal v Greens, our final two for Eureka', mm[0], mm[1]) + '</div>'
       f'<div class="yrs">{hist}</div>'
       f'<div class="fine">Meredith Memorial Hall, in Eureka: {f} formal votes, VEC count to {TS} Melbourne time. The Atlas model runs this booth\'s first preferences through past preference flows. 2022 after preferences: Labor {alp22:.0f}%. Ticks: whether Meredith\'s winner after preferences matched the party that formed government.</div>')
card('h13_meredith_2026', 'Ask Meredith, 2026', 'What did the bellwether booth say this time?',
     f'<b>One Nation\'s {sur["ONP"]} topped Meredith with {fp["ONP"]:.0f}%</b>, but after preferences the Liberals lead on both counts. With the Coalition projected to form government, that\'s five in a row.',
     vis, 'Five in a row?', foot_a='Follow the count at', h1=80,
     css=CSS_T + f'.mc{{padding:18px 26px}}.ct{{font-size:23px}}.ct span{{font-weight:500;color:{MUTED};font-size:16px;margin-left:8px}}'
         f'.fr{{display:grid;grid-template-columns:130px 1fr 76px 52px;align-items:center;gap:12px;margin-top:9px}}.fr span{{font-size:19px;font-weight:700;color:{NAVY}}}'
         f'.ft{{height:26px;position:relative}}.ft i{{position:absolute;left:0;top:0;height:18px;border-radius:4px}}.ft s{{position:absolute;left:0;top:20px;height:6px;border-radius:2px;opacity:.38}}'
         f'.fr b{{font-size:20px;color:{NAVY};text-align:right;font-variant-numeric:tabular-nums}}.fr em{{font-style:normal;font-size:15px;color:{MUTED}}}'
         f'.yrs{{display:grid;grid-template-columns:repeat(7,1fr);gap:8px;margin-top:14px}}.yb{{background:#fff;border:1px solid {LINE};border-radius:10px;padding:8px 8px 9px;font-size:14px;color:{MUTED};line-height:1.25}}'
         f'.yb span{{display:block;font-weight:800;color:{NAVY};font-size:17px}}.yb b{{display:block;color:{INK};font-size:15px;margin:2px 0}}.yb em{{font-style:normal}}'
         f'.yb.now{{background:{NAVY};border-color:{NAVY};border-top:6px solid #9FB3D6;color:#C9D6EA}}.yb.now span,.yb.now b{{color:#fff}}.yb.now b{{font-size:24px}}'
         '.vis{margin:16px 0 14px}.a{font-size:27px}')
cap13 = (f"Ask Meredith, 2026. The booth that backed the government four elections running:\n\n"
         f"One Nation {fp['ONP']:.0f}%, Liberal {fp['LIB']:.0f}%, Labor {fp['ALP']:.0f}% (41% in 2022).\n\n"
         f"After preferences, Liberal on both counts: the VEC's Labor v Liberal {vec[0][1]:.0f}%, our Liberal v Greens {mm[0][1]:.0f}%. With the Coalition projected to form government, that's five in a row.\n\n"
         "#springst #vicvotes26")
alt13 = (f'Election Booth Atlas card titled "Ask Meredith, 2026". Meredith Memorial Hall, a polling place in Eureka, backed the party that formed government at the last four state elections. '
         f'2026 first preferences, with 2022 in brackets: One Nation {fp["ONP"]:.1f}% (did not stand), Liberal {fp["LIB"]:.1f}% ({was["LIB"]:.0f}%), Labor {fp["ALP"]:.1f}% ({was["ALP"]:.0f}%), Greens {fp["GRN"]:.1f}% ({was["GRN"]:.0f}%). '
         f"After preferences: the VEC's Labor v Liberal count has Liberal {vec[0][1]:.0f}%, Labor {vec[1][1]:.0f}%; the Atlas model, using Liberal v Greens as Eureka's final two, has Liberal {mm[0][1]:.0f}%, Greens {mm[1][1]:.0f}%. "
         f'A row of boxes shows Meredith after preferences: 2002 Labor 53% backed the government; 2006 Coalition 52% missed; 2010 Coalition 51%, 2014 Labor 53%, 2018 Labor 59%, 2022 Labor 55%, all backed the government; 2026 Liberal, on track with the Coalition projected to form government. {f} formal votes, counted to {TS} Melbourne time.')

# ---------------- h14 Polwarth: two worlds ----------------
G = json.load(gzip.open('/tmp/claude-0/sp/eba/site/data/booths.json.gz')); GC = G['cols']
geo = {}
for r in G['rows']:
    d = dict(zip(GC, r))
    if d['election_id'] == 'vic2022' and d['contest_id'] == 'vic-polwarth' and d['lat']: geo[d['booth_id']] = (d['lon'], d['lat'])
for k, v in json.load(open('/tmp/claude-0/sp/eba/site/data/booth_geo_2026.json'))['booths'].items():
    if k.startswith('vic-polwarth-'): geo[k] = (v[1], v[0])
P = L['contests']['vic-polwarth']; PP = {x['candidate_id']: x['party'] for x in P['candidates']}
SH = {'LIB': ['#9DB8EC', '#2A62C9', '#1C4699'], 'GRN': ['#9ED3A9', '#2E9E4F', '#1E6F37'], 'ONP': ['#F7C08F', '#E8740C', '#B4560A'], 'ALP': ['#F0A097', '#E0453A', '#C8372D']}
lead = collections.Counter(); dots = []; nogeo = []
for bid, bb in sorted(P['booths'].items(), key=lambda kv: -(kv[1]['total'] or 0)):
    if bb['type'] != 'ordinary' or not bb['reported']: continue
    ff = sum(bb['fp'].values()); s = collections.Counter()
    for k, v in bb['fp'].items(): s[PP[k]] += v
    top, tv = s.most_common(1)[0]; sh = 100 * tv / ff; lead[top] += 1
    if bid not in geo: nogeo.append(bb['name']); continue
    if bb['name'] in ('Aireys Inlet', 'Simpson'): continue
    dots.append((*geo[bid], SH[top][0 if sh < 35 else 1 if sh < 45 else 2], 1.5 * (1.5 + math.sqrt(ff) / 20) + 5))
print('polwarth leaders', dict(lead), 'no geo', nogeo)
A = live_booth('vic-polwarth', 'vic-polwarth-aireys-inlet'); C = live_booth('vic-polwarth', 'vic-polwarth-simpson')
A22, C22 = fp22('vic-polwarth-aireys-inlet'), fp22('vic-polwarth-simpson')
for nm, (bfp, bt, bf, bs, b), col in (('Aireys Inlet', A, SH['GRN'][1]), ('Simpson', C, SH['LIB'][2])):
    lo, la = geo['vic-polwarth-' + nm.lower().replace(' ', '-')]; dots += [(lo, la, NAVY, 14), (lo, la, col, 10.5)]
seat = collections.Counter()
for x in P['candidates']: seat[x['party']] += x['fp_votes'] or 0
st = sum(seat.values()); seatp = {k: 100 * v / st for k, v in seat.items()}
seat22 = collections.Counter(); C22c = cands('vic2022')
for r in csv.DictReader(open(D + 'vic2022/fp_votes.csv')):
    if r['contest_id'] == 'vic-polwarth' and r['candidate_id'] in C22c: seat22[C22c[r['candidate_id']]['party']] += int(r['votes'] or 0)
s22 = sum(seat22.values()); seat22p = {k: 100 * v / s22 for k, v in seat22.items()}
R4 = [('Liberal', 'LIB'), ('One Nation', 'ONP'), ('Greens', 'GRN'), ('Labor', 'ALP')]
def col_html(title, sub, cur, old):
    return cards.bars_col(title, sub, [(l, COL[k], cur.get(k, 0), old.get(k, 0) or None) for l, k in R4], 70)
def two(bt):
    tt = sum(bt.values()); return sorted(((p, 100 * v / tt) for p, v in bt.items()), key=lambda x: -x[1])
vA, vC = (two(A[1]) if A[1] else []), (two(C[1]) if C[1] else [])
mA = sorted(((p, 100 * s) for p, s in M['vic-polwarth']['Aireys Inlet'].items()), key=lambda x: -x[1])
mC = sorted(((p, 100 * s) for p, s in M['vic-polwarth']['Simpson'].items()), key=lambda x: -x[1])
print('Aireys', {k: round(v, 1) for k, v in A[0].items()}, vA, mA, '| Cobden', {k: round(v, 1) for k, v in C[0].items()}, vC, mC)
# assert round(A[0]['GRN'], 1) == 38.6 and round(C[0]['LIB'], 1) == 51.0
cols = ('<div class="card cc"><div class="cols">' + col_html('Simpson', 'Inland', C[0], C22)
        + col_html('All of Polwarth', 'Counted so far', seatp, seat22p) + col_html('Aireys Inlet', 'On the Surf Coast', A[0], A22) + '</div>'
        + '<div class="key"><span><i></i>2026</span><span><i class="r"></i>2022</span></div></div>')
tp = (f'<div class="card tc"><div class="tg"><div></div><b>Simpson</b><b>Aireys Inlet</b>'
      f'<span>VEC count<em>now Liberal v Greens</em></span><div class="cl" style="background:#B9B2A4">not in yet</div><div class="cl" style="background:#B9B2A4">not in yet</div>'
      f'<span>Atlas model<em>Greens v Liberal, our final two</em></span><div class="cl" style="background:{COL[mC[0][0]]}">{PN[mC[0][0]]} {mC[0][1]:.0f}%</div><div class="cl" style="background:{COL[mA[0][0]]}">{PN[mA[0][0]]} {mA[0][1]:.0f}%</div></div></div>')
lg = '<div class="lg">' + ''.join(f'<span class="k"><i style="background:{SH[k][1]}"></i>{PN[k]} led ({lead[k]})</span>' for k in ('LIB', 'ONP', 'GRN', 'ALP') if lead[k]) + '</div>'
lab = [(*geo['vic-polwarth-simpson'], f'Simpson: Liberal {C[0]["LIB"]:.0f}%', -16, -16), (*geo['vic-polwarth-aireys-inlet'], f'Aireys Inlet: Greens {A[0]["GRN"]:.0f}%', 18, 26)]
lab += [(*geo[k], n, dx, dy) for k, n, dx, dy in (('vic-polwarth-colac', 'Colac', -14, -12), ('vic-polwarth-torquay-north', 'Torquay', 14, -10), ('vic-polwarth-apollo-bay', 'Apollo Bay', -14, 24)) if k in geo]
nrep = sum(1 for bb in P['booths'].values() if bb['type'] == 'ordinary' and bb['reported']); nlist = sum(1 for bb in P['booths'].values() if bb['type'] == 'ordinary')
card('h14_two_worlds_2026', 'One electorate, two worlds, 2026', 'Are Polwarth\'s two worlds still apart?',
     f'Yes. <b>Aireys Inlet: Greens {A[0]["GRN"]:.0f}%</b>, close to 2022. <b>Simpson: Liberal {C[0]["LIB"]:.0f}%, One Nation {C[0]["ONP"]:.0f}%</b>. After preferences, our model has them {mA[0][1]:.0f}% Greens and {mC[0][1]:.0f}% Liberal.',
     seatmap('vic_la_2022', 'vic-polwarth', dots, lab, W=952, H=360, pad=20) + lg + cols + tp
     + f'<div class="fine" style="text-align:center">Dots: the {nrep} of {nlist} polling places reported, coloured by who led on first preferences (darker = bigger share). VEC count to {TS} Melbourne time. Atlas model: each booth\'s first preferences run through past preference flows.</div>',
     'How does your booth differ from your electorate?', foot_a='Find out at', h1=68,
     css=CSS_T + f'.vis{{margin:12px 0 10px}}.a{{font-size:25px}}.q{{font-size:29px}}.lg{{display:flex;justify-content:center;gap:22px;font-size:18px;color:{INK};margin:8px 0 10px}}.lg i{{display:inline-block;width:15px;height:15px;border-radius:50%;margin-right:7px;vertical-align:-2px}}'
         f'.cc{{padding:12px 24px 12px}}.colb h3{{font-size:22px}}.colb h4{{font-size:15px}}.br{{margin-top:6px}}.br .l{{font-size:16px}}.br .t{{height:14px}}.key{{margin-top:8px;font-size:15px;justify-content:center}}'
         f'.tc{{padding:12px 24px;margin-top:10px}}.tg{{display:grid;grid-template-columns:1.25fr 1fr 1fr;gap:8px 12px;align-items:center}}.tg>b{{font-size:19px;color:{NAVY};text-align:center}}'
         f'.tg span{{font-size:18px;font-weight:800;color:{NAVY}}}.tg em{{display:block;font-style:normal;font-weight:500;font-size:14px;color:{MUTED}}}.cl{{color:#fff;font-weight:800;font-size:19px;text-align:center;border-radius:8px;padding:8px 4px}}')
cap14 = (f"One electorate, two worlds, 2026.\n\nAireys Inlet: Greens {A[0]['GRN']:.0f}%, Liberal {A[0]['LIB']:.0f}%.\n"
         f"Simpson: Liberal {C[0]['LIB']:.0f}%, One Nation {C[0]['ONP']:.0f}%.\n\n"
         f"Our model, Greens v Liberal: Aireys {mA[0][1]:.0f}% Greens, Simpson {mC[0][1]:.0f}% Liberal.\n\n#springst #vicvotes26")
alt14 = (f'Election Booth Atlas card titled "One electorate, two worlds, 2026". A map of Polwarth marks the {nrep} polling places reported so far by who led on first preferences: '
         + ', '.join(f'{PN[k]} {lead[k]}' for k in ('LIB', 'ONP', 'GRN', 'ALP') if lead[k]) + ', with Greens leads along the Surf Coast and Otways and Liberal leads inland. '
         f'First preferences, 2026 (2022 in brackets): Simpson Liberal {C[0]["LIB"]:.0f}% ({C22["LIB"]:.0f}%), One Nation {C[0]["ONP"]:.0f}% (did not stand), Greens {C[0]["GRN"]:.0f}% ({C22["GRN"]:.0f}%), Labor {C[0]["ALP"]:.0f}% ({C22["ALP"]:.0f}%); '
         f'all of Polwarth counted so far Liberal {seatp["LIB"]:.0f}% ({seat22p["LIB"]:.0f}%), One Nation {seatp["ONP"]:.0f}%, Greens {seatp["GRN"]:.0f}% ({seat22p["GRN"]:.0f}%), Labor {seatp["ALP"]:.0f}% ({seat22p["ALP"]:.0f}%); '
         f'Aireys Inlet Greens {A[0]["GRN"]:.0f}% ({A22["GRN"]:.0f}%), Liberal {A[0]["LIB"]:.0f}% ({A22["LIB"]:.0f}%), Labor {A[0]["ALP"]:.0f}% ({A22["ALP"]:.0f}%), One Nation {A[0]["ONP"]:.0f}%. '
         f"After preferences: the VEC is now counting Liberal v Greens, with these booths not in yet; the Atlas model, Greens v Liberal, has Simpson {PN[mC[0][0]]} {mC[0][1]:.0f}% and Aireys Inlet {PN[mA[0][0]]} {mA[0][1]:.0f}%. Counted to {TS} Melbourne time.")

# ---------------- h15 informal ----------------
hist = []
for y in ('vic1999', 'vic2002', 'vic2006', 'vic2010', 'vic2014', 'vic2018', 'vic2022'):
    F = I = 0
    for r in csv.DictReader(open(D + y + '/contests.csv')):
        if r['house'] == 'LA': F += int(r['formal']); I += int(r['informal'])
    hist.append((y[3:], 100 * I / (F + I)))
F = I = 0; seatinf = {}
for cid, c in L['contests'].items():
    f_, i_ = int(c['formal'] or 0), int(c['informal'] or 0); F += f_; I += i_
    if f_ + i_: seatinf[cid] = (100 * i_ / (f_ + i_), c['name'])
now = 100 * I / (F + I); hist.append(('2026', now))
print('informal', [(y, round(v, 2)) for y, v in hist], I, F + I)
RAMP = ['#EDE7F3', '#CDBEE0', '#A48BC8', '#7356A8', '#45307A']; cuts = [3.5, 4.5, 5.5, 7]
def colr(v):
    for c_, k in zip(cuts, RAMP):
        if v < c_: return k
    return RAMP[-1]
fill = {k: colr(v) for k, (v, n) in seatinf.items()}
top = sorted(seatinf.values(), reverse=True)[:5]; low = sorted(seatinf.values())[:3]
mxh = 7
colsh = ''.join(f'<div class="hc{" now" if y == "2026" else ""}"><b>{v:.1f}%</b><i style="height:{100 * v / mxh:.0f}%"></i><span>{y}{"*" if y == "2026" else ""}</span></div>' for y, v in hist)
tops = ''.join(f'<div class="tp"><span>{n}</span><b>{v:.1f}%</b></div>' for v, n in top)
lows = ', '.join(f'{n} {v:.1f}%' for v, n in low)
vis = (f'<div class="row2"><div class="card hcard"><div class="h3">Informal votes, lower house, statewide</div><div class="hcs">{colsh}</div></div>'
       f'<div class="card tcard"><div class="h3">Highest so far</div>{tops}<div class="lw">Lowest: {lows}</div></div></div>'
       f'<div class="card mcard"><div class="h3">Informal share by seat, 2026, counted so far</div>{vicmap(fill, W=470, inset_w=210)}'
       + legend(list(zip(['under 3.5%', '3.5–4.5', '4.5–5.5', '5.5–7', '7%+'], RAMP))) + '</div>'
       f'<div class="fine">* 2026: {I:,} informal of {F + I:,} lower-house votes counted to {TS} Melbourne time; early and postal votes are still being counted. Earlier years: final counts.</div>')
p22 = dict(hist)['2022']; p18 = dict(hist)['2018']
card('h15_informal_2026', 'Informal votes, 2026', 'Are fewer ballots going in the bin?',
     f'Slightly. <b>{now:.1f}% of lower-house votes counted so far are informal</b>, against {p22:.1f}% in 2022 and a peak of {p18:.1f}% in 2018.',
     vis, 'How did your seat go?', foot_a='Find out at', h1=80,
     css=f'.vis{{margin:16px 0 12px}}.row2{{display:flex;gap:12px}}.hcard{{flex:1.5;padding:14px 18px}}.tcard{{flex:1;padding:14px 18px}}.h3{{font-size:19px;font-weight:800;color:{NAVY};margin-bottom:6px}}'
         f'.hcs{{display:flex;align-items:flex-end;gap:8px;height:150px;margin-top:6px}}.hc{{flex:1;height:100%;display:flex;flex-direction:column;justify-content:flex-end;align-items:center}}'
         f'.hc i{{display:block;width:100%;background:#A48BC8;border-radius:5px 5px 0 0}}.hc b{{font-size:15px;color:{NAVY};margin-bottom:3px}}.hc span{{font-size:14px;color:{MUTED};margin-top:4px;font-weight:600}}.hc.now i{{background:#45307A}}.hc.now span{{color:{NAVY}}}'
         f'.tp{{display:flex;justify-content:space-between;font-size:18px;padding:6px 0;border-top:1px solid {LINE}}}.tp:first-of-type{{border-top:0}}.tp b{{color:{NAVY}}}.lw{{font-size:15px;color:{MUTED};margin-top:8px;line-height:1.3}}'
         f'.mcard{{margin-top:12px;padding:12px 18px 10px}}')
cap15 = (f"Informal votes, 2026: {now:.1f}% of lower-house votes counted so far, slightly down on {p22:.1f}% in 2022 and the {p18:.1f}% peak in 2018.\n\n"
         f"Highest so far: {top[0][1]} {top[0][0]:.1f}%, {top[1][1]} {top[1][0]:.1f}%, {top[2][1]} {top[2][0]:.1f}%.\n\n#springst #vicvotes26")
alt15 = (f'Election Booth Atlas card titled "Informal votes, 2026". A column chart of the statewide informal share in the lower house: '
         + ', '.join(f'{y} {v:.1f}%' for y, v in hist) + f' (2026 counted so far). Highest seats so far: ' + ', '.join(f'{n} {v:.1f}%' for v, n in top)
         + f'; lowest: {lows}. A map of Victoria with Melbourne enlarged shades each seat by its 2026 informal share. {I:,} informal of {F + I:,} votes counted to {TS} Melbourne time; early and postal votes are still being counted.')
cards.done()
for k, cap, alt in (('h13', cap13, alt13), ('h14', cap14, alt14), ('h15', cap15, alt15)):
    n = len(re.sub(r'electionboothatlas\.org\S*', 'x' * 23, cap)); print(f'\n== {k} caption {n} chars (X) / alt {len(alt)}\n{cap}')
    json.dump(dict(cap=cap, alt=alt, feed=FEED), open(f'{k}.json', 'w'))
