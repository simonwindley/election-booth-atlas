"""Batch 113: stock seat cards h75_<seat> for replies (Ivanhoe, Williamstown, Prahran, Narre Warren South, Benambra). VEC count to 9:25 pm Monday
(feed 12:42 UTC 30 Nov). VEC two-candidate count and its split by vote type; VEC three-candidate count where published; Atlas projection, votes
still to come (projected formal total minus counted) and call status from seatpack.json (seatpack.mjs: projectSeat / seatStatus on the live model).
Refresh: rerun seatpack.mjs then this script."""
import json
import cards
from cards import card, NAVY, INK, MUTED, LINE, COL
LV = json.load(open('/tmp/claude-0/sp/eba/site/data/live/latest.json')); C = LV['contests']
SP = json.load(open('/tmp/claude-0/sp/seatpack.json'))
PN = {'LIB': 'Liberal', 'NAT': 'Nationals', 'ALP': 'Labor', 'GRN': 'Greens', 'IND': 'Independent', 'ONP': 'One Nation', 'VSP': 'Socialists'}
ST = {'called': 'called', 'leaning': 'leaning, not called', 'doubt': 'in doubt'}
col = lambda p: COL.get('LIB' if p == 'NAT' else p, COL['OTH'])
out = {}
for cid, slug in [('vic-ivanhoe', 'ivanhoe'), ('vic-williamstown', 'williamstown'), ('vic-prahran', 'prahran'), ('vic-narre-warren-south', 'narre_warren_south'), ('vic-benambra', 'benambra')]:
    D = C[cid]; S = SP[cid]; K = {x['candidate_id']: x for x in D['candidates']}
    nm = lambda i: K[i]['surname'].replace('Mckeeman', 'McKeeman').replace('Mc', 'Mc') if i in K else i
    party = lambda i: PN.get(K[i]['party'], K[i]['party_name'] or K[i]['party'])
    lab = lambda i: f'{nm(i)} ({party(i)}{", disendorsed" if cid == "vic-williamstown" and nm(i) == "Lindemann" else ""})'
    tt = {x['candidate_id']: x['votes'] for x in (D.get('tcp_total') or [])}; vp = list(tt)
    FT = sum(x['fp_votes'] or 0 for x in D['candidates']); fps = sorted(D['candidates'], key=lambda x: -(x['fp_votes'] or 0))
    mxf = max(100 * (x['fp_votes'] or 0) / FT for x in fps)
    fpr = ''.join(f'<div class="fr"><span>{lab(x["candidate_id"])}</span><div class="ft"><i style="width:{100 * (100 * (x["fp_votes"] or 0) / FT) / mxf:.1f}%;background:{col(x["party"])}"></i></div><b>{100 * (x["fp_votes"] or 0) / FT:.1f}%</b></div>' for x in fps[:5])
    rest = 100 * sum(x['fp_votes'] or 0 for x in fps[5:]) / FT
    blocks = f'<div class="bx"><div class="h">First preferences counted so far · {FT:,} votes</div>{fpr}' + (f'<div class="fo">Others {rest:.1f}%</div>' if rest > 0.05 else '') + '</div>'
    if len(vp) == 2:
        a, b = sorted(vp, key=lambda i: -tt[i]); T2 = tt[a] + tt[b]; s = 100 * tt[a] / T2
        agg = {}
        for bb in D['booths'].values():
            g = agg.setdefault(bb['type'], [0, 0]); g[0] += (bb.get('tcp') or {}).get(a, 0); g[1] += (bb.get('tcp') or {}).get(b, 0)
        rows = ''
        for k, l in [('ordinary', 'Election-day booths'), ('early', 'Early votes'), ('postal', 'Postal votes')]:
            ga, gb = agg.get(k, [0, 0])
            if ga + gb < 100: continue
            sa = 100 * ga / (ga + gb)
            rows += (f'<div class="vr"><div class="vl">{l}<span>{ga + gb:,} counted</span></div><div class="vb"><i style="width:{sa:.1f}%;background:{col(K[a]["party"])}"></i><i style="flex:1;background:{col(K[b]["party"])}"></i><u></u></div>'
                     f'<div class="vn">{sa:.0f}% {nm(a)}</div></div>')
        blocks += (f'<div class="bx"><div class="h">The VEC’s two-candidate count so far · {T2:,} votes</div>'
                   f'<div class="pb"><i style="width:{s:.2f}%;background:{col(K[a]["party"])}"></i><i style="flex:1;background:{col(K[b]["party"])}"></i><u></u></div>'
                   f'<div class="pl"><span>{lab(a)} <b>{s:.1f}%</b></span><span><b>{100 - s:.1f}%</b> {lab(b)}</span></div>{rows}</div>')
    t3 = D.get('tcp3')
    if t3:
        T3 = sum(t3['total'].values()); r3 = sorted(t3['total'].items(), key=lambda kv: -kv[1])
        blocks += (f'<div class="bx"><div class="h">The VEC’s three-candidate count · {t3["booths"]} booths, {T3:,} votes</div><div class="three">'
                   + ''.join(f'<div><b style="color:{col(K[i]["party"])}">{100 * v / T3:.1f}%</b><span>{lab(i)}</span></div>' for i, v in r3) + '</div></div>')
    pr = S['pair']; come = S['expected'] - S['counted']
    w, l2 = pr[0], pr[1]
    vp_set, mp_set = set(vp), {w['id'], l2['id']}
    pairnote = '' if vp_set == mp_set or not vp else f'<div class="pn">The VEC is counting {" v ".join(nm(i) for i in vp)}; our model’s final two is {nm(w["id"])} v {nm(l2["id"])}.</div>'
    blocks += (f'<div class="two"><div class="bx"><div class="h">Still to come</div><div class="big2">~{round(come, -3):,.0f}</div><div class="sub">votes, our estimate: early, postal and absent votes not yet counted</div></div>'
               f'<div class="bx pj"><div class="h">Our projection</div><div class="big" style="color:{col(w["party"])}">{100 * w["share"]:.1f}</div><div class="who" style="color:{col(w["party"])}">{lab(w["id"])}</div>'
               f'<div class="big sm" style="color:{col(l2["party"])}">{100 * l2["share"]:.1f}</div><div class="who" style="color:{col(l2["party"])}">{lab(l2["id"])}</div><div class="tag">{ST.get(S["status"], S["status"])}</div></div></div>{pairnote}')
    vis = blocks + ('<div class="fine">VEC count to 9:25 pm Monday. Still to come: the Atlas model’s projected total less the votes counted. '
                    'Projection: Election Booth Atlas model, including the votes still to come. Estimates, not results.</div>')
    lead = f'Our projection has <b>{nm(w["id"])} ahead, {100 * w["share"]:.1f} to {100 * l2["share"]:.1f}</b>, with about {round(come, -3):,.0f} votes still to come.'
    CSS = (f'.vis{{margin:10px 0 0;display:block}}.bx{{background:#fff;border:1px solid {LINE};border-radius:16px;padding:12px 20px;margin-bottom:10px}}'
           f'.h{{font-size:14px;font-weight:800;color:{MUTED};text-transform:uppercase;letter-spacing:.04em;margin-bottom:8px}}'
           f'.pb{{display:flex;height:30px;border-radius:6px;overflow:hidden;position:relative}}.pb u,.vb u{{position:absolute;left:50%;top:-4px;bottom:-4px;border-left:2px dashed {NAVY}}}'
           f'.pl{{display:flex;justify-content:space-between;font-size:17px;margin:6px 0 4px;color:{INK}}}.pl b{{color:{NAVY}}}'
           f'.vr{{display:grid;grid-template-columns:200px 1fr 150px;gap:12px;align-items:center;margin:5px 0}}.vl{{font-size:17px;font-weight:700;color:{INK}}}.vl span{{display:block;font-size:13px;color:{MUTED};font-weight:500}}'
           f'.vb{{display:flex;height:18px;border-radius:4px;overflow:hidden;position:relative}}.vn{{font-size:17px;font-weight:800;text-align:right;color:{NAVY}}}'
           f'.three{{display:grid;grid-template-columns:repeat(3,1fr);gap:10px}}.three b{{font-size:30px;font-weight:800}}.three span{{display:block;font-size:14px;color:{INK}}}'
           f'.two{{display:grid;grid-template-columns:1fr 1.2fr;gap:10px}}.two .bx{{margin-bottom:0}}.big2{{font-size:46px;font-weight:800;color:{NAVY}}}.sub{{font-size:14px;color:{MUTED}}}'
           f'.pj{{text-align:center}}.big{{font-size:52px;font-weight:800;line-height:1}}.big.sm{{font-size:36px;margin-top:8px}}.who{{font-size:16px;font-weight:700}}'
           f'.tag{{margin-top:8px;display:inline-block;font-size:14px;font-weight:700;color:{MUTED};border:1px dashed {MUTED};border-radius:20px;padding:3px 12px}}'
           f'.fr{{display:grid;grid-template-columns:300px 1fr 70px;gap:12px;align-items:center;margin:5px 0}}.fr span{{font-size:16px;font-weight:700;color:{INK}}}.ft{{height:16px}}.ft i{{display:block;height:100%;border-radius:4px}}.fr b{{text-align:right;color:{NAVY};font-size:17px}}.fo{{font-size:14px;color:{MUTED}}}'
           f'.pn{{font-size:15px;color:{INK};margin-top:10px}}.fine{{font-size:13px;color:{MUTED};line-height:1.35;margin-top:8px}}')
    card(f'h75_{slug}', D['name'], 'Who’s ahead?', lead, vis, 'Every booth, every count.', foot_a='Live at', h1=84, css=CSS)
    out[slug] = dict(seat=D['name'], vec=[(nm(i), tt[i]) for i in vp], proj=[(nm(x['id']), round(100 * x['share'], 1)) for x in pr], come=round(come), status=S['status'])
cards.done()
print(json.dumps(out, indent=0))
json.dump(out, open('h75_summary.json', 'w'))
