"""Batch 106: h68 the race for second. Atlas model's last three (projected first preferences incl. votes still to come, VEC count to 8:45 pm
Monday, unchanged at 9:25 pm), from lad4.mjs on latest_1117.json: Williamstown, Ivanhoe, Broadmeadows."""
import json
import cards
from cards import card, NAVY, INK, MUTED, LINE, COL
SE = [('williamstown', 'Williamstown', 'Greens gain from Labor · called'), ('ivanhoe', 'Ivanhoe', 'Liberal ahead · not called'), ('broadmeadows', 'Broadmeadows', 'Labor retain · called')]
def three(slug):
    r = json.load(open(f'/tmp/claude-0/sp/vid/lad_vic-{slug}.json')); C = {f['id']: (f['name'], f['party']) for f in r['fp']}
    tot = {f['id']: f['votes'] for f in r['fp']}; T = sum(tot.values())
    for st in r['ladder']:
        alive = sorted([(v, k) for k, v in tot.items() if v > 0], reverse=True)
        if len(alive) == 3:
            out = st['id']; flows = sorted(((k, v / st['votes']) for k, v in (st['to'] or {}).items()), key=lambda x: -x[1])
            fin = sorted(((C[x['id']], x['share']) for x in r['pair']), key=lambda x: -x[1])
            return [(C[k][0], C[k][1], v, v / T) for v, k in alive], C[out], flows, C, fin
        tot[st['id']] = 0
        for k, v in (st['to'] or {}).items(): tot[k] = tot.get(k, 0) + v
PN = {'LIB': 'Liberal', 'ALP': 'Labor', 'GRN': 'Greens'}
blocks = ''
for slug, name, status in SE:
    al, out, flows, C, fin = three(slug)
    mx = max(a[3] for a in al)
    rows = ''.join(f'<div class="r{" o" if (n, p) == out else ""}"><div class="n">{n}<span>{PN.get(p, p)}</span></div><div class="t"><i style="width:{100 * sh / 0.5:.1f}%;background:{COL[p]}"></i></div><div class="v">{100 * sh:.1f}%</div></div>' for n, p, v, sh in al)
    third, second = al[2], al[1]
    gap = second[2] - third[2]
    top = flows[0]
    blocks += (f'<div class="bx"><div class="hd"><b>{name}</b><span class="pill">{status}</span></div>{rows}'
               f'<div class="nt">{PN[third[1]]} out third, about {round(gap, -1):,.0f} votes behind; {100 * top[1]:.0f}% of its preferences to {C[top[0]][0]}. '
               f'<b>{fin[0][0][0]} {100 * fin[0][1]:.1f}</b> v {fin[1][0][0]} {100 * fin[1][1]:.1f}.</div></div>')
CSS = (f'.vis{{display:block;margin-top:8px}}.bx{{background:#fff;border:1px solid {LINE};border-radius:16px;padding:12px 18px;margin-bottom:10px}}'
       f'.hd{{display:flex;align-items:center;justify-content:space-between;margin-bottom:6px}}.hd b{{font-size:26px;color:{NAVY}}}.pill{{font-size:14px;font-weight:700;color:{MUTED};border:1px dashed {MUTED};border-radius:20px;padding:2px 12px}}'
       f'.r{{display:grid;grid-template-columns:200px 1fr 80px;gap:12px;align-items:center;margin:5px 0}}.r .n{{font-size:19px;font-weight:700;color:{INK}}}.r .n span{{font-size:13px;color:{MUTED};font-weight:500;margin-left:6px}}'
       f'.r .t{{height:18px;background:#F1EDE4;border-radius:4px;position:relative}}.r .t i{{position:absolute;left:0;top:0;bottom:0;border-radius:4px}}.r .v{{font-size:19px;font-weight:800;text-align:right;color:{INK};font-variant-numeric:tabular-nums}}'
       f'.r.o .n,.r.o .v{{color:{MUTED}}}.r.o .t i{{opacity:.45}}.nt{{font-size:16px;color:{INK};margin-top:6px;line-height:1.35}}.nt b{{color:{NAVY}}}'
       f'.fine{{font-size:13px;color:{MUTED};line-height:1.35;margin-top:4px}}')
vis = blocks + ('<div class="fine">Our model’s last three: projected first preferences including the votes still to come (VEC count to 8:45 pm Monday), '
                'distributed with past preference flows and the registered how-to-vote cards. Bars: share of the vote with three candidates left (half the bar = 25%). Estimates, not results.</div>')
card('h68_race_for_second', 'The race for second', 'Who makes the final two?',
     'In Williamstown and Ivanhoe the Greens pass Labor for second, so Labor’s preferences decide it. In Broadmeadows the Greens come third.',
     vis, 'Every booth, every count.', foot_a='Live at', h1=80, css=CSS + '.vis>*{zoom:1.04}')
cards.done()
