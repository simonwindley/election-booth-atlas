"""Fix 1 Dec 2026, part 2 (on top of fix_expected_20261201.py): early votes still to come are held at the VEC's own figure.

The VEC publishes how many early ballots were cast in each district, so early votes still to come = those ballots less the
early ballots counted, at the seat's early informal rate. Only the other pools (postal, absent, provisional, election-day
booths not yet in) are scaled to fit the roll.
Usage: python3 fix_expected2_20261201.py path/to/index.html
"""
import sys

p = sys.argv[1]
s = open(p, encoding='utf-8').read()
n0 = len(s)

def rep(old, new, count=1):
    global s
    k = s.count(old)
    if k != count:
        sys.exit(f'expected {count} match(es), found {k}: {old[:90]!r}')
    s = s.replace(old, new)

if 'fixedB' in s:
    sys.exit('already applied')

rep("let outV = 0, outB = 0, floorB = 0;", "let outV = 0, outB = 0, floorB = 0, fixedB = 0;")

rep("""    const total = Math.max(size, now.formal); if (!total) continue;""",
"""    const fixed = type === 'early' && reg.early > 0;   // early votes: the VEC's own count of early ballots cast, less those counted, so held as they are (not scaled to the roll)
    if (fixed) size = Math.round(now.formal + Math.max(0, reg.early - projBallots(lc, 'early')) * (1 - projInf(cid, lc, 'early')));
    const total = Math.max(size, now.formal); if (!total) continue;""")

rep("""    const left = total - now.formal; outV += left; outB += left / (1 - projInf(cid, lc, type)); for (const g of PROJ_GROUPS) outT[g] += left * sh[g];""",
"""    const left = total - now.formal; if (fixed) fixedB += left / (1 - projInf(cid, lc, type)); else { outV += left; outB += left / (1 - projInf(cid, lc, type)); for (const g of PROJ_GROUPS) outT[g] += left * sh[g]; }""")

rep("""    pools.push({ type, label,""", """    pools.push({ type, label, fixed,""")

rep("""const wantB = Math.max(floorB, anc.ballots - countedB);""", """const wantB = Math.max(floorB, anc.ballots - countedB - fixedB);""")
rep("""for (const g of PROJ_GROUPS) tot[g] -= (1 - k) * outT[g]; expected = counted + outV * k;""",
"""for (const g of PROJ_GROUPS) tot[g] -= (1 - k) * outT[g]; expected -= (1 - k) * outV;""")
rep("""for (const q of pools) if (q.size != null) q.size = Math.round""", """for (const q of pools) if (q.size != null && !q.fixed) q.size = Math.round""")
rep("""anchor = { ...anc, k, before: counted + outV, floorBallots: floorB, countedBallots: countedB }; }""",
"""anchor = { ...anc, k, floorBallots: floorB, earlyBallotsLeft: fixedB, countedBallots: countedB }; }""")

open(p, 'w', encoding='utf-8').write(s)
print('patched', p, n0, '->', len(s))
