"""Batch 102: h65 upper house, a rough read. VEC Legislative Council group first preferences to 7:15 pm Monday 30 Nov (lc_latest.json via lc_read_0700.json):
Droop quota (1/6 of the vote) per region, full quotas then largest remainders, no preferences, no reweighting. About a quarter of enrolment counted."""
import json
import cards
from cards import card, NAVY, INK, MUTED, LINE, COL
L = json.load(open('/mnt/user-data/uploads/Election Analyser/analysis/fed_recut/lc_read_0700.json'))
SC = dict(COL); SC['COAL'] = COL['LIB']; SC['OTH'] = '#C9C2B4'
NM = {'COAL': 'Coalition', 'ONP': 'One Nation', 'ALP': 'Labor', 'GRN': 'Greens', 'VSP': 'Socialists', 'OTH': 'Others', 'LCP': 'Legalise Cannabis'}
ORDER = ['COAL', 'ONP', 'ALP', 'GRN', 'VSP']
SPEC = ['VSP', 'GRN', 'ALP', 'OTH', 'COAL', 'ONP']
tot = {}; T = E = 0
CLOSE = 0.15
def seatlist(r):
    out = []
    for p, v in r['q'].items():
        out += [(p, 'q')] * int(v)
    order = sorted(r['q'].items(), key=lambda kv: -(kv[1] - int(kv[1])))
    rem = 5 - len(out); nxt = order[rem][1] - int(order[rem][1]) if rem < len(order) else 0
    for p, v in order[:rem]:
        f = v - int(v); out.append((p, 'c' if f - nxt < CLOSE else 'r'))
    return out
SEATS = {rid: seatlist(r) for rid, r in L.items()}
kinds = {}
for rid, sl in SEATS.items():
    for p, k in sl: kinds[(p, k)] = kinds.get((p, k), 0) + 1
for r in L.values():
    T += r['T']; E += r['enr']
    for k, v in r['seats'].items(): tot[k] = tot.get(k, 0) + v
pct = 100 * T / E
def sq(p, k): return f'<span class="s s{k}" style="--c:{SC[p]}"></span>'
segs = ''
for p in SPEC:
    if not tot.get(p): continue
    segs += f'<span class="grp g-{p}">' + ''.join(sq(p, k) for k in ('q', 'r', 'c') for _ in range(kinds.get((p, k), 0))) + f'<em style="color:{SC[p] if p != "VSP" else NAVY}">{NM[p]} {tot[p]}</em></span>'
big = (f'<div class="box"><h5>Seats of 40, on first preferences counted so far</h5><div class="spec">{segs}</div>'
       '<div class="lk"><span><span class="s sq" style="--c:#6B7280"></span>Full quota on the count so far</span><span><span class="s sr" style="--c:#6B7280"></span>On remainders</span><span><span class="s sc" style="--c:#6B7280"></span>On remainders, close</span><span class="mj">21 for a majority</span></div>'
       f'<div class="cb"><div><b>{tot["COAL"] + tot["ONP"]}</b><span>Coalition + One Nation</span></div><div><b>{tot["COAL"] + tot["ALP"]}</b><span>Coalition + Labor</span></div><div><b>{tot["COAL"] + tot["GRN"]}</b><span>Coalition + Greens</span></div></div></div>')
def rname(rid): return ' '.join(w.capitalize() for w in rid.replace('vicr-', '').split('-')).replace('North Eastern', 'North-Eastern').replace('South Eastern', 'South-Eastern')
CLOSE = 0.15
cells = ''
for rid in ['vicr-northern-victoria', 'vicr-eastern-victoria', 'vicr-western-victoria', 'vicr-north-eastern-metropolitan', 'vicr-northern-metropolitan', 'vicr-western-metropolitan', 'vicr-south-eastern-metropolitan', 'vicr-southern-metropolitan']:
    r = L[rid]
    dots = ''.join(f'<span class="s s{k}" style="--c:{SC[p]}"></span>' for p, k in sorted(SEATS[rid], key=lambda x: (SPEC.index(x[0]) if x[0] in SPEC else 3, 'qrc'.index(x[1]))))
    (lp, lv), (np_, nv) = r['last'], r['next']
    note = f'Last seat: {NM[lp]} v {NM.get(np_, "Others")}, close' if lv - nv < CLOSE else f'Last seat: {NM[lp]}'
    top = sorted(r['q'].items(), key=lambda kv: -kv[1])[:4]
    sh = ' · '.join(f'{NM.get(k, k)} {100 * v / 6:.0f}%' for k, v in top)
    cells += f'<div class="rg"><div class="rh"><b>{rname(rid)}</b><div class="dt">{dots}</div></div><div class="sh">{sh}</div><div class="cl{" hot" if lv - nv < CLOSE else ""}">{note}</div></div>'
vis = (big + f'<div class="grid">{cells}</div>'
       f'<div class="fine">VEC upper house count to 7:15 pm Monday: {T:,} first preferences, about {pct:.0f}% of enrolment, mostly election-day votes. A rough read: five seats per region by quota (one-sixth of the vote each) and largest remainders, ignoring preferences and the early and postal votes still to come. Final results will differ.</div>')
CSS = (f'.vis{{margin:10px 0 4px;justify-content:flex-start}}.box{{background:#fff;border:1px solid {LINE};border-radius:16px;padding:12px 18px 14px;position:relative}}h5{{font-size:13px;font-weight:800;color:{MUTED};text-transform:uppercase;letter-spacing:.03em;margin:0 0 8px}}'
       f'.sb{{display:flex;height:44px;border-radius:7px;overflow:hidden;position:relative}}.sb i{{font-style:normal;color:#fff;font-weight:800;font-size:17px;display:flex;align-items:center;justify-content:center;white-space:nowrap;border-right:2px solid #fff}}.sb u{{position:absolute;top:-3px;bottom:-3px;border-left:3px dashed {NAVY}}}'
       f'.ml{{position:relative;font-size:13px;font-weight:700;color:{NAVY};transform:translateX(-50%);display:inline-block;margin-top:3px}}'
       f'.cb{{display:grid;grid-template-columns:1fr 1fr 1fr;gap:10px;margin-top:6px}}.cb div{{background:#F7F4EE;border-radius:10px;padding:6px 10px}}.cb b{{font-size:26px;font-weight:800;color:{NAVY}}}.cb span{{display:block;font-size:13.5px;color:{INK}}}'
       f'.grid{{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-top:10px}}.rg{{background:#fff;border:1px solid {LINE};border-radius:12px;padding:8px 12px}}.rh{{display:flex;justify-content:space-between;align-items:center}}.rh b{{font-size:17px;color:{INK}}}'
       f'.dt{{display:flex;gap:3px;align-items:center}}.dt .s{{width:18px;height:18px}}'
       f'.spec{{display:flex;gap:9px;justify-content:center;align-items:flex-end;flex-wrap:nowrap}}.grp{{display:flex;flex-wrap:nowrap;flex:none;gap:3px;align-items:flex-end;position:relative;padding-bottom:22px}}.grp em{{position:absolute;bottom:0;left:0;font-style:normal;font-size:14px;font-weight:800;white-space:nowrap}}.spec .s{{width:15px;height:34px;flex:none}}.grp.g-GRN em{{left:auto;right:0}}'
       f'.s{{display:inline-block;border-radius:4px;background:var(--c);box-sizing:border-box}}.s.sr{{background:color-mix(in srgb,var(--c) 45%,white)}}.s.sc{{background:repeating-linear-gradient(135deg,var(--c) 0 3px,color-mix(in srgb,var(--c) 30%,white) 3px 6px)}}'
       f'.lk{{display:flex;gap:16px;flex-wrap:wrap;font-size:13px;color:{INK};margin-top:4px;align-items:center}}.lk .s{{width:14px;height:14px;vertical-align:-2px;margin-right:5px}}.lk .mj{{color:{NAVY};font-weight:700}}.sh{{font-size:13px;color:{MUTED};margin-top:2px}}.cl{{font-size:13px;color:{INK};margin-top:1px}}.cl.hot{{color:#B4441B;font-weight:700}}')
card('h65_upper_house', 'Upper house: a rough read', 'Who holds the balance of power?',
     f'On first preferences counted so far, the Coalition would win about <b>{tot["COAL"]}</b> of 40 and One Nation <b>{tot["ONP"]}</b>. A majority is 21, so the Coalition would need One Nation, Labor or the Greens.',
     vis, 'Every booth, every count.', foot_a='Live at', h1=76, css=CSS + '.vis>*{zoom:1.17}.sb u{z-index:0}.sb i{position:relative;z-index:1}.sb i:nth-child(2){padding-left:0}')
cards.done()
print(tot, round(pct, 1))
