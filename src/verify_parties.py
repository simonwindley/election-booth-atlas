"""Party-code checks (added 3 Dec 2026, after Socialist Alliance turned out to share Sustainable Australia's code, and to be
filed as 'Other' in the 2026 feed). Run after any load, and before adding a new state or election:

    python3 -m src.verify_parties                      # the database (lower house, upper house, Senate) and the live feed
    python3 -m src.verify_parties --min-votes 500      # a lower bar for the 'big Other' check

1. Shared codes: a party code given to two party names with no word in common (after dropping generic words like
   'party', 'australia', 'victoria'). 'Sustainable Australia' and 'Socialist Alliance' under SAP is the case it was
   written for. Intended groupings (a party's renames, lineages) go in data/party_code_exceptions.json.
2. Big Other: party names filed as OTH whose candidates polled at least --min-votes first preferences in a contest.
   A party that size usually deserves its own code (or a mapping to a relative, like the site's flowParty).
Exits non-zero if anything turns up that isn't in the exceptions file.
"""
import os, re, sys, json, sqlite3, argparse
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GENERIC = {'party', 'the', 'of', 'australia', 'australian', 'australias', 'victoria', 'victorian', 'vic', 'and', 'for', 'inc', 'a', 'to', 'now', 'stop', 'nsw', 'qld', 'wa', 'sa', 'tas', 'act', 'nt', 'state', 'federal', 'division', 'branch'}
SKIP = {'OTH', 'IND', None, ''}


def words(name):
    w = set(re.findall(r'[a-z]+', (name or '').lower())) - GENERIC
    return {x[:-1] if len(x) > 4 and x.endswith('s') else x for x in w}   # nationals/national, socialists/socialist


def load_exceptions():
    p = os.path.join(ROOT, 'data/party_code_exceptions.json')
    return json.load(open(p)) if os.path.exists(p) else {'shared_codes': {}, 'big_other': []}


def names_by_code(db):
    out = defaultdict(lambda: defaultdict(set))   # code -> name -> {where}
    for src, sql in (('lower house', 'select election_id, party, party_name from candidates'),
                     ('upper house', 'select election_id, party, party_name from lc_candidates'),
                     ('Senate', 'select distinct election_id, party, party_name from sen_groups')):
        for e, code, name in db.execute(sql):
            if code in SKIP or not name: continue
            out[code][name.strip()].add(f'{src} {e}')
    live = os.path.join(ROOT, 'site/data/live/latest.json')
    if os.path.exists(live):
        for c in json.load(open(live))['contests'].values():
            for k in c['candidates']:
                if k.get('party') not in SKIP and k.get('party_name'): out[k['party']][k['party_name'].strip()].add('live 2026')
    return out


def shared_codes(byc, exc):
    found = []
    for code, names in sorted(byc.items()):
        ok = exc.get('shared_codes', {}).get(code, [])
        groups = []   # cluster names that share a word
        for n in names:
            if re.fullmatch(r'[A-Z]{2,4}', n.strip()): continue   # a bare abbreviation ('ALP', 'CEC', 'CA') belongs with whichever full name it abbreviates
            w = words(n); hit = [g for g in groups if g['w'] & w]
            if hit:
                g = hit[0]
                for h in hit[1:]: g['names'] |= h['names']; g['w'] |= h['w']; groups.remove(h)
                g['names'].add(n); g['w'] |= w
            else:
                groups.append({'names': {n}, 'w': set(w)})
        if len(groups) > 1:
            labels = [sorted(g['names'], key=len)[0] for g in groups]
            if all(any(l.lower() == x.lower() for x in ok) for l in labels): continue
            found.append((code, [(sorted(g['names']), sorted({s for n in g['names'] for s in names[n]})[:4]) for g in groups]))
    return found


def big_other(db, min_votes, exc):
    rows = defaultdict(list)
    q = ('select c.election_id, c.contest_id, c.party_name, c.surname, sum(f.votes) from candidates c join fp_votes f '
         'on f.election_id = c.election_id and f.contest_id = c.contest_id and f.candidate_id = c.candidate_id '
         "where c.party = 'OTH' and c.party_name is not null and c.party_name != '' group by 1, 2, 3, 4 having sum(f.votes) >= ?")
    for e, cid, name, sur, v in db.execute(q, (min_votes,)):
        rows[name.strip()].append((e, cid, sur, v))
    live = os.path.join(ROOT, 'site/data/live/latest.json')
    if os.path.exists(live):
        for cid, c in json.load(open(live))['contests'].items():
            for k in c['candidates']:
                if k.get('party') == 'OTH' and k.get('party_name') and (k.get('fp_votes') or 0) >= min_votes:
                    rows[k['party_name'].strip()].append(('live 2026', cid, k.get('surname'), k['fp_votes']))
    skip = {x.lower() for x in exc.get('big_other', [])}
    return sorted(((n, r) for n, r in rows.items() if n.lower() not in skip and not re.search(r'independent|^ind$|unaffiliated|^other$', n, re.I)),
                  key=lambda x: -max(v for *_, v in x[1]))


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--min-votes', type=int, default=1000); a = ap.parse_args()
    db = sqlite3.connect('file:' + os.path.join(ROOT, 'data/elections.sqlite') + '?mode=ro', uri=True)
    exc = load_exceptions()
    sc = shared_codes(names_by_code(db), exc); bo = big_other(db, a.min_votes, exc)
    print(f'1. Shared codes: {len(sc)} code(s) with unrelated party names')
    for code, groups in sc:
        print(f'   {code}:')
        for names, where in groups: print(f'      {" | ".join(names)}   [{", ".join(where)}]')
    print(f'2. Big Other: {len(bo)} party name(s) filed as OTH with a candidate on {a.min_votes:,}+ first preferences')
    for n, r in bo:
        top = sorted(r, key=lambda x: -x[3])[:3]
        print(f'   {n}: {len(r)} candidate(s); largest ' + '; '.join(f'{e} {cid} {s} {v:,}' for e, cid, s, v in top))
    print('Intended groupings and known Other parties go in data/party_code_exceptions.json.')
    sys.exit(1 if (sc or bo) else 0)


if __name__ == '__main__':
    main()
