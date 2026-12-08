"""Atlas upper-house projection, Victoria 2026.

1. Final first preferences per region: the upper-house count so far, plus the votes still to come by vote type.
   Expected votes of each type come from the lower house in the region's districts (counted so far + still to come,
   pools.remaining). The upper house's own count of a type is used for its remaining votes once 5,000 are in;
   otherwise election-day upper-house shares, moved by the lower house's own gap between that type and election day,
   party family by party family ('diff', 1.0 = the full gap).
2. Ballots: each group's voters are real Senate ballots (2025, plus 2022 at half weight) from the same region whose
   first party is that group's, translated onto this ballot paper (model.ballots_for). Senate voters who copied their
   party's most common sequence exactly are taken as card-followers; they follow the party's 2026 upper-house card
   instead ('htv' scales that rate). Groups with an open card keep their voters' own orders.
3. The count: five seats, quota = formal/6 + 1, group-level STV (stv.count).
Scenarios: minimum (voters who numbered the Senate minimum number exactly 5 or 6 here), diff, htv, years (which Senate
ballots: 'b' 2025 + 2022 at half weight, '25' 2025 only, 'eq' 2025 and 2022 equally; added 7 Dec, as 2025 and 2022 differ
a lot on how Liberal voters rank One Nation), tilt (added 8 Dec: minor-party voters' Labor-v-Greens split shifted towards
the Greens (+) or Labor (-) by moving that share of the favoured side's ballots to the other; 0, -0.2, +0.2), and noise
draws on the final shares; seat chances = share of scenario runs.
Usage: python3 lcproj.py <site data dir> <out json>
"""
import json, os, sys, random, math, time
from collections import Counter, defaultdict
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from model import load, dedupe, next_pref
from stv import count
from pools import remaining

FAM = lambda p: 'COAL' if p in ('LIB', 'NAT') else p if p in ('ALP', 'GRN', 'ONP', 'VSP') else 'OTH'
FAMS = ['ALP', 'COAL', 'GRN', 'ONP', 'VSP', 'OTH']
PROXY = {'DLP': 'FFP', 'ACP': 'OTH'}
TYPES = {'ordinary': 'day', 'early': 'early', 'postal': 'postal', 'absent': 'absent', 'provisional': 'absent'}
OWN = {'Australian Labor Party': 'ALP', 'Liberal': 'LIB', 'The Nationals': 'LIB', 'The Greens': 'GRN', 'One Nation Victoria': 'ONP',
       'Victorian Socialists': 'VSP', 'Legalise Cannabis Victoria': 'LCP', 'Family First': 'FFP', 'Labour DLP': 'DLP',
       'Libertarian (formerly Liberal Democrats)': 'LDP', 'Animal Justice Party': 'AJP', 'Shooters, Fishers and Farmers Party Victoria': 'SFF',
       'Australian Democrats': 'DEM', 'Affordable Housing Now – Sustainable Australia Party': 'SAP', 'Citizens Party': 'ACP'}


def share(C):
    t = sum(C.values())
    return {k: v / t for k, v in C.items()} if t else {}


def first_prefs(reg, la, dists, rem, diff=1.0):
    """-> ({group_id: projected final votes}, info)"""
    groups = reg['groups']; gfam = {g['group_id']: FAM(g['party']) for g in groups}
    lc_t = defaultdict(Counter)                      # LC counted by type, by group
    for b in reg['booths'].values():
        t = TYPES.get(b['type'])
        if t and b.get('reported') and b.get('fp'):
            for gid, v in b['fp'].items():
                lc_t[t][gid] += v
    la_t = defaultdict(Counter); la_n = Counter(); exp = Counter()
    for cid in dists:
        c = la.get(cid)
        if not c:
            continue
        party = {x['candidate_id']: x['party'] for x in c['candidates']}
        for b in c['booths'].values():
            t = TYPES.get(b['type'])
            if t and b.get('reported') and b.get('fp'):
                for k, v in b['fp'].items():
                    la_t[t][FAM(party.get(k, 'OTH'))] += v; la_n[t] += v
        for t, n in rem.get(cid, {}).items():
            exp[TYPES[t]] += n
    for t in la_n:
        exp[t] += la_n[t]
    counted = Counter({g['group_id']: g['votes'] for g in groups})
    day = share(lc_t['day']); fday = share(la_t['day'])
    fam_day = Counter()
    for gid, s in day.items():
        fam_day[gfam[gid]] += s
    final = Counter(counted); info = {}
    for t in ('day', 'early', 'postal', 'absent'):
        n_lc = sum(lc_t[t].values()); left = max(0.0, exp[t] - n_lc)
        if not left:
            continue
        if n_lc >= 5000:
            sh = share(lc_t[t]); how = 'upper-house count'
        else:
            src = share(la_t[t]) if la_n[t] > 2000 else fday
            delta = {f: diff * (src.get(f, 0) - fday.get(f, 0)) for f in FAMS}
            sh = {gid: max(0.0, s + (delta[gfam[gid]] * s / fam_day[gfam[gid]] if fam_day[gfam[gid]] else 0)) for gid, s in day.items()}
            z = sum(sh.values()); sh = {k: v / z for k, v in sh.items()}; how = 'election day + lower-house gap'
        for gid, s in sh.items():
            final[gid] += left * s
        info[t] = {'counted': round(n_lc), 'to_come': round(left), 'how': how}
    info['counted'] = sum(counted.values()); info['final'] = round(sum(final.values()))
    return final, info


def donkey_rates(year='2025'):
    """share of above-the-line Senate voters (by region) who numbered columns A, B, C, D, E straight across"""
    import gzip
    from stv import toks
    d = json.load(gzip.open(os.path.join(HERE, f'sen{year}_reg.json.gz')))
    tot, don = Counter(), Counter()
    for r, k, s, n in d['rows']:
        if k != 'A':
            continue
        T = toks(s)
        if len(T) < 5:
            continue
        tot[r] += n
        if T[:5] == ['A', 'B', 'C', 'D', 'E']:
            don[r] += n
    return {r: don[r] / tot[r] for r in tot if tot[r]}


def senate_pools(years=(('2025', 1.0), ('2022', 0.5))):
    out = []
    for y, w in years:
        P, _ = load(y, regional=True)
        out.append((P, w))
    return out


def prep_pool(pool):
    by_first = defaultdict(Counter)
    for (k, seq), n in pool.items():
        s = dedupe(seq)
        if s:
            by_first[s[0]][(k, tuple(s))] += n
    modal = {}
    for p, C in by_first.items():
        A = Counter()
        for (k, s), n in C.items():
            if k == 'A' and len(s) >= 5:
                A[s[:5]] += n
        if A:
            modal[p] = A.most_common(1)[0][0]
    return by_first, next_pref(pool), modal


def ballots(prepped, fp, standing, cards, minimum=5, src_min=6, proxy=None, htv=1.0, min_pool=300, donkey=None):
    """fp: {key: votes}; cards: {key: [keys in card order]} for parties with a full card.
    donkey: (rate, [keys of columns A, B, C, ...]) - that share of all votes, taken from column A's group, numbers straight across."""
    by_first, nx, modal = prepped
    proxy = proxy or {}; out = []; follow = {}
    if donkey and donkey[0] > 0 and donkey[1]:
        cols = donkey[1]; dv = min(0.6 * fp.get(cols[0], 0), donkey[0] * sum(fp.values()))
        if dv > 0:
            fp = dict(fp); fp[cols[0]] -= dv
            out.append((cols[:max(minimum, 5)], dv)); follow['donkey'] = round(dv / sum(fp.values()), 4)
    for party, votes in fp.items():
        if votes <= 0:
            continue
        src = party if sum(by_first[party].values()) >= min_pool else proxy.get(party, 'OTH')
        P = by_first[src]; tot = sum(P.values())
        if not tot:
            out.append(([party], votes)); continue
        ranked = nx[src].most_common()
        card = cards.get(party); m = modal.get(src) if card else None; fw = 0.0; nf = tot
        if m:
            f0 = sum(n for (k, s), n in P.items() if k == 'A' and s[:5] == m)
            fw = min(0.9 if src == party else 0.1, htv * f0 / tot); nf = tot - f0     # a stand-in pool (proxy) gets at most 10%
            out.append((card, votes * fw)); follow[party] = round(fw, 3)
        for (k, s), n in P.items():
            if m and k == 'A' and s[:5] == m:
                continue                                   # these voters are now the card-followers
            w = votes * (1 - fw) * n / nf
            body = [c for c in s if c in standing and c != party]
            seq = [party] + body
            want = minimum if (k == 'A' and len(s) == src_min) else max(minimum, len(seq))
            seq = seq[:want]
            if len(seq) < want:
                cand = [(c, x) for c, x in ranked if c in standing and c not in seq]
                if cand:
                    head = cand[:4]; hs = sum(x for _, x in head)
                    for c, x in head:
                        s2 = seq + [c]; rest = [c2 for c2, _ in cand if c2 not in s2]
                        out.append(((s2 + rest)[:want], w * x / hs))
                    continue
            out.append((seq, w))
    return out, follow


def units(prepped_list, parties, standing, cards, minimum, proxy, htv):
    """{party: Counter{seq tuple: share of that party's voters}} merged across Senate years (weights normalised)"""
    U = {}; follow = {}
    W = sum(w for _, w in prepped_list)
    for party in parties:
        C = Counter()
        for pp, w in prepped_list:
            b, f = ballots(pp, {party: 1.0}, standing, cards, minimum=minimum, proxy=proxy, htv=htv)
            for seq, x in b:
                C[tuple(seq)] += x * w / W
            if party in f:
                follow[party] = follow.get(party, 0) + f[party] * w / W
        U[party] = C
    return U, follow


def assemble(U, fp, donkey, minimum):
    B = Counter()
    fp = dict(fp); don = 0.0
    if donkey and donkey[0] > 0 and donkey[1]:
        cols = donkey[1]; don = min(0.6 * fp.get(cols[0], 0), donkey[0] * sum(fp.values()))
        fp[cols[0]] -= don; B[tuple(cols[:max(minimum, 5)])] += don
    for p, v in fp.items():
        for seq, x in U[p].items():
            B[seq] += v * x
    return [(list(s), w) for s, w in B.items() if w > 0], don


def setup(base):
    live = os.path.join(base, 'live')
    lc = json.load(open(os.path.join(live, 'lc_latest.json')))
    la = json.load(open(os.path.join(live, 'latest.json')))['contests']
    daily = json.load(open(os.path.join(live, 'daily.json')))
    R = json.load(open(os.path.join(base, 'lc_regions.json')))['regions']
    noms = json.load(open(os.path.join(base, 'lc_nominations_2026.json')))['regions']
    return lc, la, daily, R, noms


def load_cards(path, reg):
    """{region: {key: [keys]}} from raw/htv/cards_vic2026_lc.json; key = party code or OTH:<letter>"""
    C = json.load(open(path))['cards'] if path and os.path.exists(path) else {}
    out = defaultdict(dict)
    for rid, r in reg.items():
        L2k = {g['letter']: (g['party'] if g['party'] != 'OTH' else f"OTH:{g['letter']}") for g in r['groups'] if g['letter']}
        for k, v in C.items():
            if not k.startswith(rid + '|') or v.get('kind') != 'order':
                continue
            own = OWN.get(k.split('|', 1)[1])
            keys = [L2k[x] for x in v['order'] if x in L2k]
            if keys and (own is None or keys[0] == own or (own == 'LIB' and keys[0] in ('LIB', 'NAT'))):
                out[rid].setdefault(keys[0], keys)
    return out


YEARS = {'b': {'2025': 1.0, '2022': 0.5}, '25': {'2025': 1.0}, 'eq': {'2025': 1.0, '2022': 1.0}}


def mix(per_year, weights):
    """weighted mixture of per-year units (U, follow), weights normalised"""
    W = sum(weights.values()); U = {}; follow = {}
    for y, w in weights.items():
        Uy, fy = per_year[y]
        for party, C in Uy.items():
            U.setdefault(party, Counter())
            for seq, x in C.items():
                U[party][seq] += x * w / W
        for party, f in fy.items():
            follow[party] = follow.get(party, 0) + f * w / W
    return U, follow


NO_TILT = {'ALP', 'GRN', 'LIB', 'NAT', 'ONP'}
# which two parties the tilt scenario shifts between, and whose voters it leaves alone, by region (default: Labor v Greens,
# minor parties only). Northern Metro's last seat is Greens v Socialists (added 8 Dec): every other party's voters are tilted.
TILT_PAIR = {'vicr-northern-metropolitan': ('GRN', 'VSP')}
TILT_KEEP = {'vicr-northern-metropolitan': {'GRN', 'VSP'}}


def tilt_units(U, f, pair=('ALP', 'GRN'), keep=NO_TILT):
    """shift voters' split between the two parties in pair: f > 0 moves that share of the ballots ranking pair[0] above
    pair[1] (or pair[0] and not pair[1]) to the same ballot with the two swapped; f < 0 the reverse. Voters of the parties in
    keep are untouched."""
    if not f:
        return U
    a, g = pair if f > 0 else pair[::-1]
    out = {}
    for party, C in U.items():
        if party in keep:
            out[party] = C; continue
        N = Counter()
        for seq, x in C.items():
            s = list(seq)
            if a in s and (g not in s or s.index(a) < s.index(g)):
                sw = [g if t == a else a if t == g else t for t in s]
                N[seq] += x * (1 - abs(f)); N[tuple(sw)] += x * abs(f)
            else:
                N[seq] += x
        out[party] = N
    return out


def run(base, cards_path=None, scen=None, draws=4, seed=7, verbose=True, only=None):
    t0 = time.time()
    lcj, la, daily, R, noms = setup(base)
    reg = lcj['regions']; rem = remaining(la, daily)
    pools = {y: load(y, regional=True)[0] for y in ('2025', '2022')}
    cards = load_cards(cards_path, reg)
    drate = donkey_rates()
    scen = scen or [dict(minimum=mn, diff=d, htv=h, years=y, tilt=t) for t in (0.0, -0.2, 0.2) for y in YEARS for mn in (5, 6) for d in (0.5, 1.0, 1.5) for h in (1.0, 1.5)]
    rnd = random.Random(seed); res = {}
    for rid, r in reg.items():
        if only and rid not in only:
            continue
        dists = R[rid]['districts']
        key, cands = {}, {}
        ncand = {g['letter']: len(g['candidates']) for g in noms.get(rid, [])}
        for g in r['groups']:
            k = g['party'] if g['party'] != 'OTH' else f"OTH:{g['letter'] or g['name']}"
            key[g['group_id']] = k; cands[k] = ncand.get(g['letter'], 1) if g['letter'] else 1
        names = {key[g['group_id']]: g['name'] for g in r['groups']}
        standing = {k for k in key.values() if not k.startswith('OTH:')} | {k for k in key.values() if k.startswith('OTH:')}
        prox = dict(PROXY); prox.update({k: 'OTH' for k in key.values() if k.startswith('OTH:')})
        prepped = {y: prep_pool(P[rid]) for y, P in pools.items()}
        cols = [key[g['group_id']] for g in sorted((g for g in r['groups'] if g['letter']), key=lambda g: (len(g['letter']), g['letter']))]
        dk = (0.95 * drate.get(rid, 0.0045), cols)
        fp_cache = {}; ucache = {}
        tallies = Counter(); seatsets = Counter(); runs = 0; base_run = None
        for sc in scen:
            if sc['diff'] not in fp_cache:
                fp_cache[sc['diff']] = first_prefs(r, la, dists, rem, sc['diff'])
            fpv, info = fp_cache[sc['diff']]
            yrs = sc.get('years', 'b')
            for y in YEARS[yrs]:
                uk = (sc['minimum'], sc['htv'], y)
                if uk not in ucache:
                    ucache[uk] = units([(prepped[y], 1.0)], list(key.values()), standing, cards.get(rid, {}), sc['minimum'], prox, sc['htv'])
            U, follow = mix({y: ucache[(sc['minimum'], sc['htv'], y)] for y in YEARS[yrs]}, YEARS[yrs])
            U = tilt_units(U, sc.get('tilt', 0.0), TILT_PAIR.get(rid, ('ALP', 'GRN')), TILT_KEEP.get(rid, NO_TILT))
            tot = sum(fpv.values()); sh0 = {key[g]: v / tot for g, v in fpv.items()}
            rem_frac = max(0.05, 1 - info['counted'] / max(1, info['final']))
            for d in range(draws + 1):
                if d == 0:
                    sh = dict(sh0)
                else:     # noise on the final shares: bigger with more still to come
                    sh = {k: max(0.0, s + rnd.gauss(0, max(0.0012, 0.07 * s) * rem_frac / 0.45)) for k, s in sh0.items()}
                    z = sum(sh.values()); sh = {k: v / z for k, v in sh.items()}
                fp = {k: v * 100000 for k, v in sh.items()}
                B, don = assemble(U, fp, dk, sc['minimum'])
                isbase = d == 0 and sc['minimum'] == 5 and sc['diff'] == 1.0 and sc['htv'] == 1.0 and yrs == 'b' and not sc.get('tilt')
                el, tr = count(B, 5, groups=set(fp), cands=cands, log=isbase)
                runs += 1
                for k, n in Counter(el).items():
                    tallies[(k, n)] += 1
                seatsets[tuple(sorted(el))] += 1
                if isbase:
                    base_run = {'snaps': tr['snaps'], 'elected': el, 'steps': [(a, g, round(q, 3)) for a, g, q in tr['steps']], 'quota': tr['quota'],
                                'exhausted': round(tr['exhausted'] / tr['formal'], 4), 'fp': {k: round(v, 5) for k, v in sorted(sh0.items(), key=lambda x: -x[1])},
                                'follow': dict({k: round(v, 3) for k, v in follow.items()}, donkey=round(don / 100000, 4)), 'info': info}
        # seat chances: P(party wins at least n seats)
        parties = sorted({k for (k, n) in tallies})
        chance = {}
        for p in parties:
            mx = max(n for (k, n) in tallies if k == p)
            chance[p] = [round(sum(c for (k, n), c in tallies.items() if k == p and n >= j) / runs, 3) for j in range(1, mx + 1)]
        res[rid] = {'name': R[rid]['name'], 'names': names, 'base': base_run, 'chance': chance,
                    'seatsets': [[list(s), round(c / runs, 3)] for s, c in seatsets.most_common(6)], 'runs': runs}
        if verbose:
            top = seatsets.most_common(1)[0]
            print(f"{R[rid]['name']:<28} base {', '.join(base_run['elected'])} | most common {sorted(top[0])} {100 * top[1] / runs:.0f}% | "
                  + ' '.join(f"{p}:{'/'.join(str(round(100 * x)) for x in v)}" for p, v in sorted(chance.items(), key=lambda x: -sum(x[1]))), flush=True)
    out = {'generated': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()), 'lc_fetched': lcj.get('fetched_at'), 'scenarios': scen, 'draws': draws,
           'regions': res, 'secs': round(time.time() - t0)}
    return out


if __name__ == '__main__':
    # python3 lcproj.py <site data dir> <out json> [cards json] [draws] [region ids, comma-separated: run only these]
    # python3 lcproj.py merge <out json> <part json> ...   (join per-region runs into one file)
    if sys.argv[1] == 'merge':
        parts = [json.load(open(f)) for f in sys.argv[3:]]
        o = dict(parts[0]); o['regions'] = {}
        for p in parts:
            o['regions'].update(p['regions'])
        o['generated'] = max(p['generated'] for p in parts); o['secs'] = sum(p['secs'] for p in parts)
        json.dump(o, open(sys.argv[2], 'w'), separators=(',', ':')); print('merged', len(o['regions']), 'regions ->', sys.argv[2])
        sys.exit(0)
    base = sys.argv[1]; outp = sys.argv[2]; cards = sys.argv[3] if len(sys.argv) > 3 else None
    draws = int(sys.argv[4]) if len(sys.argv) > 4 else 4
    only = set(sys.argv[5].split(',')) if len(sys.argv) > 5 else None
    o = run(base, cards, draws=draws, only=only)
    json.dump(o, open(outp, 'w'), separators=(',', ':'))
    print('wrote', outp, o['secs'], 's')
