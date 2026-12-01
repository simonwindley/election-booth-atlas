"""Project the 2026 Victorian upper house, region by region, from Senate ballots.

1. First preferences: the upper-house count so far (mostly election-day booths), with the votes still to come added
   by the lower house's own differences between vote types in the same region (early, postal, absent against
   election day), party family by party family.
2. Ballots: each group's voters are Senate ballots from the same region that put that party first (2025, with 2022
   alongside at half weight), translated onto this region's ballot paper (model.ballots_for).
3. The count: five seats, quota = formal/6 + 1 (stv.count), with each group's number of candidates.
Scenarios: voters who numbered the Senate minimum number exactly 5 here (base), or keep going to 6 (fewer exhaust).
"""
import json, gzip, sys
from collections import Counter, defaultdict
from model import load, ballots_for
from stv import count

LIVE = '/tmp/claude-0/sp/feedtest/data/live/'
DATA = '/tmp/claude-0/sp/feedtest/data/'
FAM = lambda p: 'COAL' if p in ('LIB', 'NAT') else p if p in ('ALP', 'GRN', 'ONP', 'VSP') else 'OTH'
PROXY = {'DLP': 'FFP', 'ACP': 'OTH'}


def la_by_type(la, dists):
    """lower house in these districts: votes by family for each vote type counted so far, and the expected size of each type"""
    sh = defaultdict(Counter)
    for cid in dists:
        c = la.get(cid)
        if not c:
            continue
        party = {x['candidate_id']: x['party'] for x in c['candidates']}
        for b in c['booths'].values():
            if not b.get('reported') or not b.get('fp'):
                continue
            t = {'ordinary': 'day', 'early': 'early', 'postal': 'postal', 'absent': 'absent'}.get(b['type'])
            if not t:
                continue
            for k, v in b['fp'].items():
                sh[t][FAM(party.get(k, 'OTH'))] += v
    return sh


def project(reg, la_sh, sizes):
    """LC first preferences by group, with the votes still to come added by the lower house's vote-type differences"""
    groups = reg['groups']
    day = Counter(); tot_day = 0
    for b in reg['booths'].values():
        if b['type'] == 'ordinary' and b.get('reported') and b.get('fp'):
            for gid, v in b['fp'].items():
                day[gid] += v; tot_day += v
    counted = {g['group_id']: g['votes'] for g in groups}
    lc_formal = sum(counted.values())
    share = lambda C, f: C[f] / sum(C.values()) if sum(C.values()) else 0
    # expected final LA family shares in the region against its election-day shares
    fams = ['ALP', 'COAL', 'GRN', 'ONP', 'VSP', 'OTH']
    d_day = {f: share(la_sh['day'], f) for f in fams}
    final = Counter()
    for t, n in sizes.items():
        src = la_sh[t] if sum(la_sh[t].values()) > 2000 else la_sh['day']
        for f in fams:
            final[f] += n * share(src, f)
    final_sh = {f: final[f] / sum(final.values()) for f in fams}
    delta = {f: final_sh[f] - d_day[f] for f in fams}
    # LC: election-day group shares, shifted by family (shared within a family in proportion), scaled to the expected LC formal
    gfam = {g['group_id']: FAM(g['party']) for g in groups}
    fam_day = Counter()
    for gid, v in day.items():
        fam_day[gfam[gid]] += v / tot_day
    out = {}
    for g in groups:
        gid = g['group_id']; s = day[gid] / tot_day if tot_day else 0
        f = gfam[gid]
        out[gid] = max(0.0, s + (delta[f] * s / fam_day[f] if fam_day[f] else 0))
    z = sum(out.values())
    return {gid: v / z for gid, v in out.items()}, lc_formal


def run(pool_years=(('2025', 1.0), ('2022', 0.5)), minimum=5, projected=True, verbose=True):
    lc = json.load(open(LIVE + 'lc_latest.json'))['regions']
    la = json.load(open(LIVE + 'latest.json'))['contests']
    R = json.load(open(DATA + 'lc_regions.json'))['regions']
    noms = json.load(open(DATA + 'lc_nominations_2026.json'))['regions']
    left = json.load(open('/tmp/claude-0/sp/left_2347.json'))
    pools = []
    for y, w in pool_years:
        P, _ = load(y, regional=True); pools.append((P, w))
    res = {}
    for rid, reg in lc.items():
        dists = R[rid]['districts']
        la_sh = la_by_type(la, dists)
        sizes = Counter()
        for cid in dists:
            for q in left.get(cid, {}).get('pools', []):
                t = {'ordinary': 'day', 'early': 'early', 'postal': 'postal', 'absent': 'absent', 'provisional': 'absent'}[q['t']]
                if q['t'] == 'ordinary':
                    sizes['day'] += left[cid]['expected'] - sum(x.get('n') or 0 for x in left[cid]['pools'] if x['t'] != 'ordinary')
                else:
                    sizes[t] += q.get('n') or 0
        if projected:
            sh, formal = project(reg, la_sh, sizes)
        else:
            formal = sum(g['votes'] for g in reg['groups']); sh = {g['group_id']: g['votes'] / formal for g in reg['groups']}
        # group keys: party code, or OTH:<letter> for unnamed / minor groups we can't place in Senate ballots
        key, cands = {}, {}
        ncand = {g['letter']: len(g['candidates']) for g in noms.get(rid, [])}
        for g in reg['groups']:
            k = g['party'] if g['party'] != 'OTH' else f"OTH:{g['letter'] or g['name']}"
            key[g['group_id']] = k; cands[k] = ncand.get(g['letter'], 1) if g['letter'] else 1
        fp = {key[gid]: v * 100000 for gid, v in sh.items()}
        standing = {k for k in fp if not k.startswith('OTH:')}
        prox = dict(PROXY); prox.update({k: 'OTH' for k in fp if k.startswith('OTH:')})
        ballots = []
        for P, w in pools:
            pool = P[rid]
            b = ballots_for(pool, fp, standing, minimum=minimum, src_min=6, proxy=prox)
            ballots += [(s, x * w) for s, x in b]
        el, info = count(ballots, 5, groups=set(fp), cands=cands)
        steps = info['steps']
        res[rid] = {'name': R[rid]['name'], 'elected': el, 'fp': {k: round(v / 100000, 4) for k, v in sorted(fp.items(), key=lambda x: -x[1])},
                    'last': [(a, g, round(q, 3)) for a, g, q in steps[-4:]], 'exhausted': round(info['exhausted'] / info['formal'], 3)}
        if verbose:
            print(f"{R[rid]['name']:<28} {', '.join(el)}   | last: {res[rid]['last'][-3:]} | exhausted {100 * res[rid]['exhausted']:.1f}%")
    tally = Counter(FAM(k.split(':')[0]) if not k.startswith('OTH') else 'OTH' for r in res.values() for k in r['elected'])
    if verbose:
        print('Council:', dict(tally))
    return res


if __name__ == '__main__':
    mn = int(sys.argv[1]) if len(sys.argv) > 1 else 5
    proj = (sys.argv[2] != 'now') if len(sys.argv) > 2 else True
    r = run(minimum=mn, projected=proj)
    json.dump(r, open(f'lc2026_min{mn}_{"proj" if proj else "now"}.json', 'w'), indent=1)
