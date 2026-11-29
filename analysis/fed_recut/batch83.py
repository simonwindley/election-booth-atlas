"""Batch 83: h44 final two. The VEC is recounting 22 seats where its Saturday-night indicative count had the wrong pair (announced 29 Nov).
For the 20 settled to two candidates: VEC indicative pair, our election-night model (index_nocal replay: no 2026 retuning) at 12:10am Sunday, and the pair now being counted."""
import json, datetime as dt
import cards
from cards import card, NAVY, INK, MUTED, LINE, COL
P = '/tmp/claude-0/sp/'
CB = [('Labor v Liberal', 'ALP-LIB', ['Cranbourne', 'Dandenong', 'Hastings', 'Kalkallo', 'Mill Park', 'Mulgrave', 'Narre Warren North', 'Narre Warren South', 'Thomastown', 'Yan Yean']),
      ('Greens v Liberal', 'GRN-LIB', ['Albert Park', 'Brighton', 'Caulfield', 'Eltham', 'Evelyn', 'Malvern', 'Melbourne', 'Nepean', 'Polwarth']),
      ('Labor v One Nation', 'ALP-ONP', ['Melton'])]
ORDER = ['ALP', 'GRN', 'LIB', 'ONP', 'IND']; NM = {'ALP': 'Labor', 'GRN': 'Greens', 'LIB': 'Liberal', 'ONP': 'One Nation', 'IND': 'Ind.'}
norm = lambda ps: sorted({'LIB' if p in ('LIB', 'NAT', 'COAL') else p for p in ps}, key=ORDER.index)
gv = {r['seat']: r for r in json.load(open(P + 'gv.json'))}
snap = [s for s in json.load(open(P + 'replay.json'))['index_nocal.html'] if s['at'].startswith('2026-11-28T13:10')][0]
mod = {r['seat']: r['proj'] for r in snap['rows']}
TS = (dt.datetime.fromisoformat(snap['at']) + dt.timedelta(hours=11)).strftime('%-I:%M %p').lower()
rows = []; ok = 0
for grp, pr, seats in CB:
    for s in seats:
        v = norm(gv[s]['vecPair']); m = norm([x[0] for x in mod[s]]); f = pr.split('-'); good = m == f; ok += good
        rows.append(dict(grp=grp, seat=s, vec=v, mod=m, fin=f, ok=good))
n = len(rows); print(ok, '/', n, [r['seat'] for r in rows if not r['ok']], snap['pctEnrol'], TS)
TXT = {'ONP': '#fff', 'IND': '#fff'}
def pill(p, odd=False):
    c = COL.get(p, '#888'); return f'<i class="pl{" odd" if odd else ""}" style="background:{c}">{NM[p]}</i>'
def pair(ps, ref=None): return '<span class="pr">' + ''.join(pill(p, ref is not None and p not in ref) for p in ps) + '</span>'
body = ''; last = None
for r in rows:
    if r['grp'] != last:
        body += f'<tr class="gh"><td colspan="5">Now counted as {r["grp"]}</td></tr>'; last = r['grp']
    body += (f'<tr class="{"" if r["ok"] else "miss"}"><td class="sn">{r["seat"]}</td><td>{pair(r["vec"], r["fin"])}</td><td>{pair(r["mod"], r["fin"])}</td>'
             f'<td class="mk"><b class="{"y" if r["ok"] else "n"}">{"&#10003;&#xFE0E;" if r["ok"] else "&#10007;&#xFE0E;"}</b></td></tr>')
tbl = (f'<table class="ft"><tr class="hd"><th>Seat</th><th>VEC, Saturday night</th><th>Our model, {TS}</th><th></th></tr>{body}</table>'
       f'<div class="kk"><i class="pl odd" style="background:#999">faded</i> = not in the final two now being counted</div>')
vis = tbl + (f'<div class="fine">Our election-night model, replayed on the VEC count to {TS} Sunday ({snap["pctEnrol"]:.0f}% of enrolment counted), without the preference retuning added since. '
             f'Final pairs are those the VEC announced for its new counts on 29 Nov; Ivanhoe and Williamstown get three-candidate counts and are left out.</div>')
CSS = (f'.vis{{margin:14px 0 8px;justify-content:flex-start}}.ft{{width:100%;border-collapse:collapse;background:#fff;border:1px solid {LINE};border-radius:16px;overflow:hidden}}'
       f'.ft th{{text-align:left;font-size:15px;color:{MUTED};font-weight:700;padding:9px 12px 7px;border-bottom:1px solid {LINE}}}'
       f'.ft td{{padding:2.5px 12px;font-size:17px;color:{INK};border-bottom:1px solid #F1EDE4}}.ft td.sn{{font-weight:700;color:{NAVY};width:250px}}'
       f'.ft tr.gh td{{font-size:14px;font-weight:800;color:{NAVY};text-transform:uppercase;letter-spacing:.04em;padding:9px 12px 4px;background:#FAF7F0}}'
       f'.pr{{display:inline-flex;gap:5px}}.pl{{font-style:normal;font-size:14px;font-weight:700;color:#fff;border-radius:6px;padding:2px 8px;display:inline-block}}.pl.odd{{opacity:.3}}'
       f'.mk{{text-align:center;width:44px}}.mk b{{display:inline-block;width:22px;height:22px;line-height:22px;border-radius:50%;color:#fff;font-family:"DejaVu Sans",sans-serif;font-size:14px;font-weight:700;text-align:center}}.mk b.y{{background:#2E9E4F}}.mk b.n{{background:#C0392B}}tr.miss td.sn{{color:#8A8478}}'
       f'.kk{{font-size:14px;color:{MUTED};margin-top:8px}}.kk .pl{{font-size:12px}}')
card('h44_final_two', 'Who makes the final two?', 'The VEC is recounting 22 seats where its Saturday-night count had the wrong pair. Did our model see it coming?',
     f'Replaying our election-night model at midnight: it had the right final two in <b>{ok} of the {n}</b> seats now settled to two candidates.',
     vis, 'Every booth, every seat.', foot_a='Live at', h1=76, css=CSS)
cards.done()
miss = [r for r in rows if not r['ok']]
alt = (f'Election Booth Atlas card titled "Who makes the final two?": the VEC is recounting 22 seats where its Saturday-night indicative count had the wrong pair. '
       f'Replaying our election-night model at {TS} Sunday, it had the right final two in {ok} of the {n} seats now settled to two candidates. A table lists each seat with the VEC\'s Saturday pair and our pair. '
       + ' '.join(f'Now counted as {g}: ' + '; '.join(f'{r["seat"]} (VEC {" v ".join(NM[p] for p in r["vec"])}, ours {" v ".join(NM[p] for p in r["mod"])}{"" if r["ok"] else ", missed"})' for r in rows if r['grp'] == g) + '.' for g, _, _ in CB)
       + f' Model replayed without the preference retuning added since; Ivanhoe and Williamstown get three-candidate counts and are left out.')
json.dump(dict(alt=alt, ok=ok, n=n, miss=[r['seat'] for r in miss], snap=snap['at']), open('h44.json', 'w')); print(len(alt))
alt_x = (f'Card: "Who makes the final two?" The VEC is recounting 22 seats where its Saturday-night count had the wrong pair. Replaying our election-night model at {TS} Sunday, it had the right final two in {ok} of the {n} seats settled to two candidates. '
         f'Right: Cranbourne, Dandenong, Kalkallo, Mill Park, Mulgrave, Narre Warren North and South, Thomastown (Labor v Liberal); Albert Park, Brighton, Caulfield, Evelyn, Malvern, Melbourne, Nepean, Polwarth (Greens v Liberal). '
         f'Missed: Hastings, Yan Yean, Eltham, Melton. Model replayed without later preference retuning.')
d = json.load(open('h44.json')); d['alt_x'] = alt_x; json.dump(d, open('h44.json', 'w')); print('alt', len(d['alt']), 'alt_x', len(alt_x))
