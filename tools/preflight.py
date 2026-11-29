"""Pre-flight check: is every model input for the coming election present, complete and fresh?
    python3 tools/preflight.py [election_id]      (default vic2026)
Prints PASS / WARN / FAIL per input and exits 1 on any FAIL. Run it at every milestone of the runbook, and always before polling day."""
import sys, os, json, gzip, time, glob
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); S = os.path.join(R, 'site', 'data')
E = sys.argv[1] if len(sys.argv) > 1 else 'vic2026'; YR = E[-4:]; BASE = 'vic2022'
res = []
def say(level, item, msg): res.append((level, item, msg))
def load(p):
    for q in (p, p + '.gz'):
        if os.path.exists(q): return json.load(gzip.open(q) if q.endswith('.gz') else open(q)), q
    return None, None
def age_days(p): return (time.time() - os.path.getmtime(p)) / 86400
def rows(d):   # the site's column-packed tables: {'cols': [...], 'rows': [[...]]}
    if isinstance(d, dict) and 'cols' in d: return [dict(zip(d['cols'], r)) for r in d['rows']]
    return d if isinstance(d, list) else []

contests, p = load(os.path.join(S, f'c{YR}_contests.json')); contests = rows(contests)
cands, _ = load(os.path.join(S, f'c{YR}_candidates.json')); cands = rows(cands)
la = [c for c in (contests or []) if (c.get('house') or 'LA') == 'LA'] if isinstance(contests, list) else []
say('PASS' if len(la) >= 88 else 'FAIL', 'Candidates and contests', f'{len(la)} lower-house contests in {os.path.basename(p) if p else "nothing found"}')

pf, p = load(os.path.join(S, 'pref_flows.json'))
say('PASS' if pf else 'FAIL', 'Preference flows', f'{os.path.basename(p)}, updated {age_days(p):.0f} days ago' if pf else 'pref_flows.json missing')
be, p = load(os.path.join(S, 'ballot_effects.json'))
say('PASS' if be else 'WARN', 'Ballot-order effects', 'present' if be else 'ballot_effects.json missing (model runs without ballot order)')

base, _ = load(os.path.join(S, f'htv_{BASE}.json'))
say('PASS' if base else 'FAIL', f'How-to-vote cards, {BASE} (typical orderings, follow rates)', f'{sum(len(v) for v in base["cards"].values())} cards' if base else 'missing')
htv, p = load(os.path.join(S, f'htv_{E}.json'))
if not htv:
    reg = os.path.join(S, 'live', 'daily.json'); n = 0
    if os.path.exists(reg): n = len((json.load(open(reg)).get('htv') or {}).get('cards', []))
    pdfs = len(glob.glob(os.path.join(R, 'raw', 'htv', YR, '*.pdf')))
    say('FAIL', f'How-to-vote cards, {E}', f'htv_{E}.json missing: the model will ignore this year\'s cards. Register has {n} entries; {pdfs} PDFs downloaded to raw/htv/{YR}. '
        f'Next: python3 tools/fetch_htv.py site/data/live/daily.json raw/htv/{YR}, then parse.')
else:
    cov = len(htv['cards']); seats = {c['contest_id'] if isinstance(c, dict) else c for c in la}
    miss = []
    if isinstance(cands, list):
        for party in ('ALP', 'LIB', 'GRN'):
            stand = {c['contest_id'] for c in cands if c.get('party') == party}
            have = {cid for cid, cs in htv['cards'].items() if any(x.get('party') == party for x in cs)}
            if stand and len(have & stand) / len(stand) < 0.8: miss.append(f'{party} cards in {len(have & stand)}/{len(stand)} seats')
    say('PASS' if cov >= 0.9 * max(1, len(seats)) and not miss else 'WARN', f'How-to-vote cards, {E}', f'cards for {cov} contests' + (('; low coverage: ' + ', '.join(miss)) if miss else ''))

dem = sorted(glob.glob(os.path.join(S, 'demog_booth_*.json*')))
say('PASS' if dem else 'WARN', 'Booth demographics', os.path.basename(dem[-1]) if dem else 'none')
geo, p = load(os.path.join(S, f'booth_geo_{YR}.json'))
nb = len(geo.get('booths', geo)) if geo else 0
say('PASS' if nb else 'FAIL', 'Booth locations (new venues)', f'{nb} new {YR} venues located in {os.path.basename(p)}; returning venues come from the venue history' if geo else f'booth_geo_{YR}.json missing')
app = open(os.path.join(R, 'site', 'app.html')).read()
calib = f'CALIB_{YR}' in app
say('PASS' if calib else 'WARN', 'Calibration', f'CALIB_{YR} in app.html (fixed, fitted on election night)' if calib else 'no calibration for this election yet (expected before the count)')
live_cal = os.path.exists(os.path.join(S, 'live', 'calibration.json'))
say('PASS' if live_cal else 'WARN', 'Live recalibration', 'live/calibration.json present' if live_cal else 'not built yet: flows do not update as counts come in')
rules, _ = load(os.path.join(R, 'rules', 'voting_rules.json'))
ok = bool(rules) and any(E[:3] in json.dumps(k).lower() for k in (rules if isinstance(rules, list) else [rules]))
say('PASS' if ok else 'WARN', 'Voting rules (card wording)', 'rules/voting_rules.json present' if rules else 'missing')
lv = os.path.join(S, 'live', 'latest.json')
if os.path.exists(lv): say('PASS' if age_days(lv) < 1 else 'WARN', 'Live feed', f'latest.json {age_days(lv) * 24:.1f} hours old')

w = max(len(r[1]) for r in res)
for lvl, item, msg in res: print(f'{lvl:4}  {item:<{w}}  {msg}')
fails = sum(r[0] == 'FAIL' for r in res); warns = sum(r[0] == 'WARN' for r in res)
print(f'\n{fails} fail, {warns} warn, {len(res) - fails - warns} pass'); sys.exit(1 if fails else 0)
