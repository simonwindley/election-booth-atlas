"""Site (30 Nov 2026): label disendorsed candidates. The ballot (and the VEC) keep the party name after nominations close, so the feed says
'Liberal'; the site now shows 'Liberal (disendorsed)' wherever the live party name is used, and the seat's projection block carries a note."""
import sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    c = s.count(old); assert c == n, (old[:80], c); s = s.replace(old, new)
rep("function rebuildLiveTables(latest) {",
"""// Candidates disendorsed by their party after nominations closed: still on the ballot (and in the VEC's results) under the party's name.
const DISENDORSED = { 'vic-williamstown': [{ surname: 'lindemann', label: 'Liberal, disendorsed', note: 'Paul Lindemann was disendorsed by the Liberal Party during the campaign. He is still on the ballot, and in the VEC\\'s results, as the Liberal candidate, so his votes are counted here under that name; without party backing, his own voters\\' preferences may be less predictable than a normal Liberal\\'s.' }], 'vic-preston': [{ surname: 'guardiani', label: 'One Nation Victoria, disendorsed', note: 'Franco Guardiani was disendorsed by One Nation during the campaign. He is still on the ballot, and in the VEC\\'s results, as the One Nation candidate, so his votes are counted here under that name; without party backing, his own voters\\' preferences may be less predictable than a normal One Nation candidate\\'s.' }], 'vic-bendigo-west': [{ surname: 'harisopoulos', label: 'Family First, disendorsed', note: 'Christos Harisopoulos was disendorsed by Family First during the campaign. He is still on the ballot, and in the VEC\\'s results, as the Family First candidate, so his votes are counted here under that name.' }] };
function markDisendorsed(latest) { const L = latest && latest.contests; if (!L) return; for (const [cid, list] of Object.entries(DISENDORSED)) { const c = L[cid]; if (!c) continue; for (const d of list) for (const x of c.candidates || []) if (String(x.surname || '').toLowerCase() === d.surname) x.party_name = d.label; } }
function rebuildLiveTables(latest) {
  markDisendorsed(latest);""")
rep("  if (P.tcp.hybrid3) { const H = P.tcp.hybrid3;",
"""  for (const d of DISENDORSED[cid] || []) detail.append(h('div', { class: 'hint' }, d.note));
  if (P.tcp.hybrid3) { const H = P.tcp.hybrid3;""")
open(p, 'w', encoding='utf-8').write(s); print('ok')
