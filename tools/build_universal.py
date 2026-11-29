"""Build the two universal tables every analysis and the model can read:
  data/prefs/pref_transfers.csv : every exclusion in every lower-house distribution of preferences we hold (state, by-elections, federal),
                                  one row per (exclusion, receiving candidate)
  data/htv/htv_cards.csv        : every parsed how-to-vote card, one row per numbered box
Re-run any time: python3 tools/build_universal.py   (adds 2026 cards automatically once site/data/htv_vic2026.json exists)"""
import csv, json, os, glob, collections
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D = os.path.join(R, 'data')

def cands(e):
    p = os.path.join(D, e, 'candidates.csv')
    return {r['candidate_id']: r for r in csv.DictReader(open(p))} if os.path.exists(p) else {}
def contests(e):
    p = os.path.join(D, e, 'contests.csv')
    return {r['contest_id']: r for r in csv.DictReader(open(p))} if os.path.exists(p) else {}
nm = lambda c: (f"{c.get('surname','')}, {c.get('given_name','')}".strip(', ') if c else '')

# ---- preference transfers
out = []; n_el = 0
for dop in sorted(glob.glob(os.path.join(D, '*', 'dop.csv'))):
    e = os.path.basename(os.path.dirname(dop)); C = cands(e); K = contests(e); n_el += 1
    by = collections.defaultdict(list)
    for r in csv.DictReader(open(dop)): by[r['contest_id']].append(r)
    for cid, rows in by.items():
        nos = sorted({int(r['count_no']) for r in rows})
        for n in nos[1:]:
            rs = [r for r in rows if int(r['count_no']) == n]
            ex = [r for r in rs if r['excluded'] == '1'] or [r for r in rs if float(r['transfer'] or 0) < 0]
            if not ex: continue
            x = ex[0]; moved = -float(x['transfer'] or 0)
            if moved <= 0: continue
            remaining = [r for r in rs if r['candidate_id'] != x['candidate_id'] and r['excluded'] != '1' and float(r['progressive_total'] or 0) > 0]
            rem_p = '|'.join(sorted({(C.get(r['candidate_id']) or {}).get('party', '?') for r in remaining}))
            fc = C.get(x['candidate_id'])
            for r in rs:
                v = float(r['transfer'] or 0)
                if r['candidate_id'] == x['candidate_id'] or v <= 0: continue
                tc = C.get(r['candidate_id'])
                out.append(dict(election=e, contest_id=cid, contest=(K.get(cid) or {}).get('contest_name', ''), count=n,
                                from_candidate=x['candidate_id'], from_name=nm(fc), from_party=(fc or {}).get('party', ''),
                                to_candidate=r['candidate_id'], to_name=nm(tc), to_party=(tc or {}).get('party', ''),
                                votes=int(round(v)), moved=int(round(moved)), share=round(v / moved, 4),
                                n_remaining=len(remaining), remaining_parties=rem_p))
cols = list(out[0].keys())
with open(os.path.join(D, 'prefs', 'pref_transfers.csv'), 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=cols); w.writeheader(); w.writerows(out)
print(f'pref_transfers.csv: {len(out):,} rows from {n_el} elections')

# ---- how-to-vote cards
reg = {}
for p in glob.glob(os.path.join(R, 'raw', 'htv', 'register_*.json')) + [os.path.join(R, 'site', 'data', 'live', 'daily.json')]:
    if not os.path.exists(p): continue
    j = json.load(open(p)); cs = j['cards'] if 'cards' in j else (j.get('htv') or {}).get('cards', [])
    yr = 'vic2022' if '2022' in p else 'vic2026'
    for c in cs:
        for cid in (c.get('contest_ids') or [c.get('contest_id')]): reg.setdefault((yr, cid, str(c.get('registration'))), c)
rows = []
for p in sorted(glob.glob(os.path.join(R, 'site', 'data', 'htv_vic*.json'))):
    e = os.path.basename(p)[4:-5]; C = cands(e); H = json.load(open(p))
    checked = set(H.get('checked', []))
    for cid, cards in H['cards'].items():
        for cd in cards:
            rg = reg.get((e, cid, str(cd.get('reg'))), {})
            for i, x in enumerate(cd['order'], 1):
                c = C.get(x)
                rows.append(dict(election=e, house='LA', contest_id=cid, registration=cd.get('reg', ''), registrant=cd.get('registrant', ''),
                                 card_party=cd.get('party', ''), owner_candidate=cd.get('owner', ''), position=i, candidate_id=x,
                                 candidate_name=nm(c), candidate_party=(c or {}).get('party', ''), registered=cd.get('registered', ''),
                                 pdf=rg.get('pdf', ''), parse_check='checked' if str(cd.get('reg')) in checked else ''))
cols = ['election', 'house', 'contest_id', 'registration', 'registrant', 'card_party', 'owner_candidate', 'position', 'candidate_id', 'candidate_name', 'candidate_party', 'registered', 'pdf', 'parse_check']
with open(os.path.join(D, 'htv', 'htv_cards.csv'), 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=cols); w.writeheader(); w.writerows(rows)
print(f'htv_cards.csv: {len(rows):,} rows; elections: {sorted({r["election"] for r in rows})}; cards: {len({(r["election"], r["contest_id"], r["registration"], r["owner_candidate"]) for r in rows}):,}')
