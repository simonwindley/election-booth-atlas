"""The 2026 lower-house results in the same shape as data/vic2022 (so build_db loads them like any other election),
from the final live feed (site/data/live/latest.json: the VEC's district pages, read to the end of the count).

Writes data/vic2026_results/: contests, candidates, booths, fp_votes (informal as candidate 'INFORMAL'), tcp_votes,
dop, final_pair, and tcp_indicative (the 24 seats where the VEC's booth-level two-candidate count is for its
indicative pair, not the final two from the distribution: the VEC does not redo booth counts for the final pair).
data/vic2026 (the pre-election register) is left alone; build_db skips that folder and reads this one.
Usage: python3 tools/load_vic2026_results.py   (from the project root)"""
import json, os, csv

SRC = 'site/data/live/latest.json'
OUT = 'data/vic2026_results'
EID = 'vic2026'


def w(name, cols, rows):
    with open(os.path.join(OUT, name + '.csv'), 'w', newline='') as f:
        wr = csv.writer(f); wr.writerow(cols); wr.writerows(rows)
    print(f'{name}: {len(rows)} rows')


def main():
    L = json.load(open(SRC)); cs = L['contests']
    os.makedirs(OUT, exist_ok=True)
    contests, cands, booths, fp, tcp, dop, final, ind = [], [], [], [], [], [], [], []
    for cid in sorted(cs):
        c = cs[cid]; byid = {x['candidate_id']: x for x in c['candidates']}
        el = [x for x in c['candidates'] if x.get('elected')]
        assert len(el) == 1, (cid, len(el))
        e = el[0]
        contests.append([EID, cid, c['name'], 'LA', c.get('enrolment'), c['formal'], c['informal'], c['total_votes'], f"{e['name']} {e.get('party_name') or ''}".strip()])
        for x in c['candidates']:
            cands.append([EID, cid, x['candidate_id'], x['surname'], x['given_name'], x.get('party_name') or '', '', x['party'], x['ballot_position'], int(bool(x.get('elected')))])
        fpids = [x['candidate_id'] for x in c['final_pair']]
        for x in c['final_pair']:
            final.append([EID, cid, x['candidate_id'], x['votes']])
        pairs = set()
        for bid in sorted(c['booths']):
            b = c['booths'][bid]
            booths.append([EID, cid, bid, b['name'], b['type'], '', '', '', '', '', ''])
            for k, v in (b.get('fp') or {}).items():
                fp.append([EID, cid, bid, k, v])
            if b.get('informal') is not None and b.get('fp'):
                fp.append([EID, cid, bid, 'INFORMAL', b['informal']])
            for k, v in (b.get('tcp') or {}).items():
                tcp.append([EID, cid, bid, k, v])
            if b.get('tcp'):
                pairs.add(tuple(sorted(b['tcp'])))
        for r in c.get('dop') or []:
            dop.append([EID, cid, r['count_no'], r['candidate_id'], r['transfer'], r['progressive_total'], r['excluded']])
        if pairs and pairs != {tuple(sorted(fpids))}:
            bp = sorted(pairs)[0]
            ind.append([EID, cid, '/'.join(byid[i]['party'] for i in bp), '/'.join(byid[i]['party'] for i in fpids)])
        # checks: booth first preferences add up to each candidate's total; the final pair adds up to the formal vote
        for x in c['candidates']:
            s = sum((b.get('fp') or {}).get(x['candidate_id'], 0) for b in c['booths'].values())
            assert s == x['fp_votes'], (cid, x['candidate_id'], s, x['fp_votes'])
        fs = sum(x['votes'] for x in c['final_pair'])
        if fs != c['formal']:   # the VEC's own distribution can end a few votes short (Mordialloc 2026: 13); keep its figures
            last = max(r['count_no'] for r in c['dop']); dl = sum(r['progressive_total'] for r in c['dop'] if r['count_no'] == last)
            assert fs == dl, (cid, 'final pair', fs, 'distribution', dl)
            print(f'  note: {cid} final pair {fs:,} v formal {c["formal"]:,} (as the VEC distribution has it)')
    w('contests', ['election_id', 'contest_id', 'contest_name', 'house', 'enrolment', 'formal', 'informal', 'total_votes', 'elected'], contests)
    w('candidates', ['election_id', 'contest_id', 'candidate_id', 'surname', 'given_name', 'party_name', 'party_ab_src', 'party', 'ballot_position', 'elected'], cands)
    w('booths', ['election_id', 'contest_id', 'booth_id', 'booth_name', 'booth_type', 'premises', 'address', 'suburb', 'postcode', 'lat', 'lon'], booths)
    w('fp_votes', ['election_id', 'contest_id', 'booth_id', 'candidate_id', 'votes'], fp)
    w('tcp_votes', ['election_id', 'contest_id', 'booth_id', 'candidate_id', 'votes'], tcp)
    w('dop', ['election_id', 'contest_id', 'count_no', 'candidate_id', 'transfer', 'progressive_total', 'excluded'], dop)
    w('final_pair', ['election_id', 'contest_id', 'candidate_id', 'votes'], final)
    w('tcp_indicative', ['election_id', 'contest_id', 'booth_pair', 'final_pair'], ind)


if __name__ == '__main__':
    main()
