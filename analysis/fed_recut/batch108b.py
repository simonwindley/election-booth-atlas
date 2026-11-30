"""Batch 108b: h70b the inner west goes green (no Liberal framing; for a progressive crowd). Same data as batch108."""
exec(open('batch108.py').read().split("card('h70_west'")[0].replace('cards.done()', ''))
W2, H2 = 560, 470
pts2 = pts
sc2 = min((W2 - 10) / ((x1 - x0) * k), (H2 - 10) / (y1 - y0)); ox2 = (W2 - (x1 - x0) * k * sc2) / 2; oy2 = (H2 - (y1 - y0) * sc2) / 2
fx = lambda x: ox2 + (x - x0) * k * sc2; fy = lambda y: oy2 + (y1 - y) * sc2
W, H = W2, H2
NM = {'vic-footscray': 'Footscray', 'vic-williamstown': 'Williamstown', 'vic-laverton': 'Laverton', 'vic-tarneit': 'Tarneit', 'vic-melton': 'Melton'}
def name_or_val(c):
    v = chg(c, 'GRN')[1]; return (NM[c] + ' ' if c in NM else '') + f'{v:+.0f}'
m = smap(lambda c: gcol(chg(c, 'GRN')[1]), name_or_val).replace('fill="#fff" stroke="rgba(0,0,0,.4)" stroke-width="3" paint-order="stroke">Williamstown', f'fill="{NAVY}">Williamstown')
m = m.replace('fill="#fff" stroke="rgba(0,0,0,.4)" stroke-width="3" paint-order="stroke">Footscray', f'fill="{NAVY}" stroke="#fff" stroke-width="3" paint-order="stroke">Footscray')
assert f'fill="{NAVY}">Williamstown' in m and 'stroke-width="3" paint-order="stroke">Footscray' in m
ft = chg('vic-footscray', 'GRN'); wt = chg('vic-williamstown', 'GRN'); fa = chg('vic-footscray', 'ALP')[1]; wa = chg('vic-williamstown', 'ALP')[1]
wl = L['vic-williamstown']; t3 = wl['tcp3']['total']; T = sum(t3.values()); C = {x['candidate_id']: x for x in wl['candidates']}
t3s = sorted(((C[q]['surname'], 100 * v / T) for q, v in t3.items()), key=lambda x: -x[1])
pc = lambda cid, s: float(next(x['pct'] for x in L[cid]['candidates'] if x['surname'] == s)[:-1])
def seat(title, lines):
    return f'<div class="sb"><b>{title}</b>' + ''.join(f'<div class="st"><span>{a}</span>{b}</div>' for a, b in lines) + '</div>'
G = lambda s: f'<u>{s}</u>'
side = (seat('Footscray', [('Greens first preferences', f'{G(f"Pereyra {ft[0]:.1f}%")} ({ft[1]:+.1f}), first place'), ('Labor first preferences', f'{fa:+.1f} points'),
                           ('Projected, after preferences', f'{G("Pereyra " + str(round(R["vic-footscray"]["pair"][0][2])) + "%")}')])
        + seat('Williamstown, from third', [('Greens first preferences', f'{G(f"Hocking {wt[0]:.1f}%")} ({wt[1]:+.1f}), third'), ('Labor first preferences', f'{wa:+.1f} points'),
                                           (f'VEC three-way count, {wl["tcp3"]["booths"]} booths', ' · '.join(G(f'{n} {s:.1f}') if n == 'Hocking' else f'{n} {s:.1f}' for n, s in t3s)),
                                           ('Projected, after preferences', G(f'Hocking {R["vic-williamstown"]["pair"][0][2]:.0f}%'))]))
gk = ''.join(f'<i style="background:{c}"></i>' for t, c in GSTEP)
vis = (f'<div class="two2"><div class="pn"><div class="pt">Greens first preferences<span>change since 2022, points</span></div>{m}'
       f'<div class="ky gk">{gk}<em>0</em><em>+2</em><em>+4</em><em>+6</em><em>+8</em></div></div><div>{side}</div></div>'
       '<div class="note">The Greens’ biggest rises in the west came further out, in Laverton (+8.9) and Tarneit (+8.4), where they’re not projected to win.</div><div class="fine">Melbourne’s west: Labor won all 11 of these seats in 2022. First preferences counted so far, v 2022 on the same boundaries. '
       'Projections include the votes still to come, from the VEC count to Monday night; Williamstown’s uses the VEC’s three-way count. Estimates, not results.</div>')
CSS2 = (CSS + f'.two2{{display:grid;grid-template-columns:1.15fr 1fr;gap:12px;align-items:start}}.sb{{background:#fff;border:1px solid {LINE};border-radius:14px;padding:10px 16px;margin-bottom:10px}}'
        f'.sb b{{font-size:21px;color:{NAVY}}}.st{{font-size:16.5px;color:{INK};margin-top:5px;font-variant-numeric:tabular-nums}}.st span{{display:block;font-size:13px;color:{MUTED};font-weight:600}}'
        f'.note{{font-size:17px;color:{INK};background:#fff;border:1px solid {LINE};border-radius:12px;padding:10px 16px;margin-top:10px}}.st u{{text-decoration:none;color:{COL["GRN"]};font-weight:800}}.a{{font-size:26px}}')
card('h70b_inner_west', 'The inner west goes green', 'How are the Greens winning Footscray and Williamstown?',
     f'Not with a much bigger vote: Greens first preferences rose 1 to 2 points in both, while <b>Labor’s fell 20</b>. Preferences do the rest, in Williamstown from third place.',
     vis, 'Every booth, every count.', foot_a='Live at', h1=74, css=CSS2)
cards.done()
