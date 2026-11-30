"""Batch 105: h67 Labor's least-bad booths. VEC booth two-candidate counts (Labor v Coalition) to 8:45 pm Monday 30 Nov (latest_0953.json),
matched by booth to 2022 (same booth id), election-day booths with 200+ two-candidate votes; seats Labor won in 2022 that our projection has it losing.
Two booths excluded where the VEC's two-candidate figures don't fit the first preferences (Bungaree, Little River). Source: fix/altona.mjs + filter (altona2.json)."""
import json
import cards
from cards import card, NAVY, INK, MUTED, LINE, COL
A = json.load(open('/tmp/claude-0/sp/fix/altona2.json')); ok = A['ok']
lost = sorted([r for r in ok if r['prevWin'] == 'ALP' and r['projWin'] != 'ALP'], key=lambda r: -r['sw'])
import statistics as st
med = st.median([r['sw'] for r in lost]); nseat = len({r['cid'] for r in lost})
ai = next(i for i, r in enumerate(lost) if r['bid'] == 'vic-point-cook-altona-meadows')
LO, HI = -20, 10
x = lambda v: 100 * (v - LO) / (HI - LO)
ALP, LIB = COL['ALP'], COL['LIB']
def row(i, r, hl=False):
    s = 100 * r['sw']; a, b = (x(s), x(0)) if s < 0 else (x(0), x(s))
    return (f'<div class="rw{" hl" if hl else ""}"><div class="rk">{i + 1}</div><div class="bn">{r["booth"]}<span>{r["seat"]}</span></div>'
            f'<div class="vv">{100 * r["alp22"]:.1f} → {100 * r["alp26"]:.1f}</div>'
            f'<div class="tr"><i style="left:{a:.2f}%;width:{b - a:.2f}%;background:{ALP if s > 0 else LIB}"></i><u style="left:{x(0):.2f}%"></u><em style="left:{x(100 * med):.2f}%"></em></div>'
            f'<div class="sw" style="color:{ALP if s > 0 else LIB}">{s:+.1f}</div></div>')
rows = ''.join(row(i, r, i == ai) for i, r in enumerate(lost[:ai + 1]))
pc = sorted([r for r in ok if r['cid'] == 'vic-point-cook'], key=lambda r: -r['sw'])
dots = ''.join(f'<i class="{"a" if r["bid"] == "vic-point-cook-altona-meadows" else ""}" style="left:{x(100 * r["sw"]):.2f}%" title="{r["booth"]}"></i>' for r in pc)
ticks = ''.join(f'<b style="left:{x(t):.2f}%">{t:+d}</b>' if t else f'<b style="left:{x(0):.2f}%">0</b>' for t in (-20, -15, -10, -5, 0, 5, 10))
vis = (f'<div class="bx"><div class="hd"><span></span><span>Booth</span><span>Labor two-party, 2022 → 2026</span><span>Swing, points</span><span></span></div>{rows}'
       f'<div class="rw ax"><div></div><div></div><div></div><div class="tr">{ticks}</div><div></div></div><div class="lg"><span><em></em>The typical booth in these seats: {100 * med:.1f}</span></div>'
       f'<div class="pcl">In Point Cook, Altona Meadows was the best of the seat’s {len(pc)} booths; {pc[-1]["booth"]} swung {100 * pc[-1]["sw"]:.1f}.</div></div>'
       f'<div class="fine">VEC two-candidate counts (Labor v Coalition) to 8:45 pm Monday. Election-day booths matched to the same booth in 2022, with 200+ votes; '
       f'{len(lost)} booths in the {nseat} seats Labor won in 2022 and our projection now has it losing. Two booths left out where the VEC’s two-candidate figures don’t fit the first preferences. '
       f'Booth catchments can shift between elections. Counts, not final results.</div>')
CSS = (f'.vis{{margin:6px 0 0;display:block}}.bx{{background:#fff;border:1px solid {LINE};border-radius:16px;padding:8px 18px 10px;margin-bottom:10px}}'
       f'.hd,.rw{{display:grid;grid-template-columns:30px 250px 150px 1fr 56px;gap:10px;align-items:center}}.hd{{font-size:12px;font-weight:800;color:{MUTED};text-transform:uppercase;letter-spacing:.03em;padding:4px 0;border-bottom:1px solid {LINE}}}'
       f'.rw{{padding:1px 0;border-bottom:1px solid #F4F0E8}}.rw.hl{{background:#FFF4D6;border-radius:8px;outline:2px solid #E8B93C}}.rk{{font-size:14px;color:{MUTED};text-align:right;font-variant-numeric:tabular-nums}}'
       f'.bn{{font-size:16px;font-weight:700;color:{INK};line-height:1.1}}.bn span{{display:block;font-size:12px;color:{MUTED};font-weight:500}}.vv{{font-size:15px;color:{INK};font-variant-numeric:tabular-nums}}'
       f'.tr{{position:relative;height:14px}}.tr i{{position:absolute;top:0;bottom:0;border-radius:3px}}.tr u{{position:absolute;top:-4px;bottom:-4px;border-left:2px solid {NAVY}}}.tr em{{position:absolute;top:-3px;bottom:-3px;border-left:2px dashed {MUTED}}}'
       f'.sw{{font-size:17px;font-weight:800;text-align:right;font-variant-numeric:tabular-nums}}'
       f'.rw.ax{{border:0;padding-top:2px}}.ax .tr b{{position:absolute;top:0;transform:translateX(-50%);font-size:12px;color:{MUTED};font-weight:600}}'
       f'.lg{{font-size:13px;color:{MUTED};margin-top:2px;text-align:right}}.lg em{{display:inline-block;width:0;height:12px;border-left:2px dashed {MUTED};margin-right:6px;vertical-align:-1px}}'
       f'.h{{font-size:13px;font-weight:800;color:{MUTED};text-transform:uppercase;letter-spacing:.04em;margin-bottom:6px}}.pc{{position:relative;height:26px;margin:0 66px 0 460px;border-bottom:1px solid {LINE}}}'
       f'.pc i{{position:absolute;top:5px;width:16px;height:16px;border-radius:50%;background:{LIB};opacity:.55;transform:translateX(-50%)}}.pc i.a{{opacity:1;background:#E8B93C;outline:2px solid {NAVY}}}.pc u{{position:absolute;top:0;bottom:-4px;border-left:2px solid {NAVY}}}'
       f'.pcl{{font-size:16px;color:{INK};margin-top:8px;padding-top:8px;border-top:1px solid {LINE}}}.pcb{{position:relative}}.pcb .h{{position:absolute;left:18px;top:16px;width:420px}}'
       f'.fine{{font-size:12px;color:{MUTED};line-height:1.35;margin-top:4px}}')
card('h67_least_bad', 'Labor’s least-bad booths', 'Was Altona Meadows its best in a seat it lost?',
     f'Nearly. Of {len(lost)} booths in the {nseat} seats Labor held and our projection has it losing, Altona Meadows ranks <b>{ai + 1}th</b>: Labor down 4.7 points against a typical fall of {-100 * med:.0f}.',
     vis, 'Every booth, every count.', foot_a='Live at', h1=74, css=CSS + '.vis>*{zoom:.97}')
cards.done()
print(ai + 1, len(lost), nseat, med, [(r['booth'], round(100 * r['sw'], 1)) for r in lost[:5]])
