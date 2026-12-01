"""A group-level single-transferable-vote count (Senate / Victorian upper house).

Ballots are group orders with a count. Groups elect seats in turn: a group at or over a quota elects one member and keeps
its surplus for its next candidate (the ballot's weight falls by quota / group total); when no group has a quota, the
lowest group is excluded and its ballots move to their next continuing group, or exhaust. When the groups left equal
the seats left, they are all elected. Quota = floor(formal / (seats + 1)) + 1.
"""
import re
from collections import defaultdict

TOK = re.compile(r'\[[A-Z]+\]|[A-Z]')


def toks(s):
    return [t.strip('[]') for t in TOK.findall(s)]


def count(ballots, seats, groups=None, cands=None, log=False):
    """ballots: list of (sequence list, weight). Returns (elected list of group ids in order, trace).
    Same rules as before; running totals kept per group (faster)."""
    formal = sum(w for s, w in ballots if s)
    quota = int(formal // (seats + 1)) + 1
    cont = set(groups) if groups else {g for s, _ in ballots for g in s}
    piles = defaultdict(list); totals = defaultdict(float)
    for s, w in ballots:
        if s and w > 0:
            piles[s[0]].append([s, 0, w]); totals[s[0]] += w
    elected, trace, exhausted = [], [], 0.0
    snaps = []
    snap = lambda: snaps.append({'q': {g: round(totals[g] / quota, 4) for g in cont if totals[g] > 0}, 'ex': round(exhausted / quota, 4), 'el': list(elected)}) if log else None
    snap()

    def move(b):
        s, pos, w = b
        for i in range(pos + 1, len(s)):
            if s[i] in cont:
                b[1] = i
                piles[s[i]].append(b); totals[s[i]] += w
                return True
        return False

    while len(elected) < seats:
        if trace: snap()
        left = seats - len(elected)
        if len(cont) <= left:
            for g in sorted(cont, key=lambda g: -totals[g]):
                elected.append(g)
                trace.append(('fill', g, totals[g] / quota))
            break
        top = max(cont, key=lambda g: totals[g])
        if totals[top] >= quota:
            elected.append(top)
            f = (totals[top] - quota) / totals[top]
            for b in piles[top]:
                b[2] *= f
            trace.append(('quota', top, totals[top] / quota))
            totals[top] *= f
            if cands and elected.count(top) >= cands.get(top, 99):
                cont.discard(top)
                totals[top] = 0.0
                for b in piles.pop(top, []):
                    if not move(b):
                        exhausted += b[2]
            continue
        low = min(cont, key=lambda g: totals[g])
        cont.discard(low)
        trace.append(('exclude', low, totals[low] / quota))
        totals[low] = 0.0
        for b in piles.pop(low, []):
            if not move(b):
                exhausted += b[2]
    if log: snap()
    return elected, {'quota': quota, 'formal': formal, 'exhausted': exhausted, 'steps': trace, 'snaps': snaps}
