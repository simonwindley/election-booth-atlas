"""Ticket-free upper-house ballots built from real Senate ballots.

Each party's voters are represented by the Senate ballots that put that party first (in the same region where
possible), re-weighted to the party's first-preference vote in the target count. Each ballot is translated onto the
target ballot paper: parties not standing are skipped. A voter who numbered exactly the Senate minimum (6) is taken to
number exactly the target minimum; if skipping absent parties leaves them short of it, the gap is filled from what the
same party's other voters ranked next (split across the likely choices, then greedily).
"""
import json, gzip
from collections import Counter, defaultdict
from stv import toks


def load(year, regional=True):
    """-> {region or 'VIC': Counter{(kind, tuple(codes)): n}}, groups"""
    if regional:
        d = json.load(gzip.open(f'sen{year}_reg.json.gz'))
        G = d['groups']; out = defaultdict(Counter)
        for r, k, s, n in d['rows']:
            seq = tuple(G[t][1] for t in toks(s)); out[r][(k, seq)] += n; out['VIC'][(k, seq)] += n
        return out, G
    d = json.load(gzip.open(f'sen{year}.json.gz')); G = d['groups']; out = defaultdict(Counter)
    for div, v, k, s, n in d['rows']:
        out['VIC'][(k, tuple(G[t][1] for t in toks(s)))] += n
    return out, G


def dedupe(seq):
    seen, out = set(), []
    for c in seq:
        if c not in seen:
            seen.add(c); out.append(c)
    return out


def next_pref(pool):
    """For each first-preference party: how often each other party appears in its voters' top six (a simple ranking)."""
    nx = defaultdict(Counter)
    for (k, seq), n in pool.items():
        s = dedupe(seq)
        for i, c in enumerate(s[1:7]):
            nx[s[0]][c] += n * (7 - i)
    return nx


def ballots_for(pool, fp, standing, minimum=5, src_min=6, proxy=None, min_pool=300):
    """pool: Counter{(kind, seq)}; fp: {party: votes}; standing: parties on the target ballot.
    Returns [(seq, weight)]. Parties in fp with no (or thin) pool use proxy[party] voters, with the party put first."""
    proxy = proxy or {}
    by_first = defaultdict(Counter)
    for (k, seq), n in pool.items():
        s = dedupe(seq)
        if s:
            by_first[s[0]][(k, tuple(s))] += n
    nx = next_pref(pool)
    out = []
    for party, votes in fp.items():
        if votes <= 0:
            continue
        src = party if sum(by_first[party].values()) >= min_pool else proxy.get(party, 'OTH')
        P = by_first[src]; tot = sum(P.values())
        if not tot:
            out.append(([party], votes)); continue
        for (k, s), n in P.items():
            w = votes * n / tot
            body = [c for c in s if c in standing and c != party]
            seq = [party] + body
            if k == 'A' and len(s) == src_min:          # numbered the minimum: numbers the target minimum
                want = minimum
            else:                                         # went further: keep what they wrote, at least the minimum
                want = max(minimum, len(seq))
            seq = seq[:want]
            if len(seq) < want:                           # fill the gap from what this party's voters rank next
                cand = [(c, x) for c, x in nx[src].most_common() if c in standing and c not in seq]
                if cand:
                    head = cand[:4]; hs = sum(x for _, x in head)
                    for c, x in head:
                        s2 = seq + [c]
                        rest = [c2 for c2, _ in cand if c2 not in s2]
                        out.append(((s2 + rest)[:want], w * x / hs))
                    continue
            out.append((seq, w))
    return out
