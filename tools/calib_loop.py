"""Keep the 2026 preference-flow calibration (site/data/calib_2026.json) in step with the count. Started by tools/count.sh beside the feed.

    python3 tools/calib_loop.py              # check every 10 minutes; refit when the count has moved enough; adopt only past the guardrails
    python3 tools/calib_loop.py --once       # one check (refit if due), then stop
    python3 tools/calib_loop.py --once --force --dry-run   # refit now and say what it would do, without adopting

When a refit is due (an hour since the last one and the VEC's two-candidate counts have grown, or 20 minutes and they've grown 2%,
or a new full distribution of preferences is out), it builds site/index_fit.html, serves site/ on a spare port and runs
tools/calib/calib_fit.mjs on a copy of the latest feed. The candidate is adopted only if:
  - it beats the calibration in force on seats it was not fitted to (4-fold cross-validation) at all three smoothing settings,
    and at the chosen setting by at least --margin points of average error;
  - no flow multiplier moves by more than a factor of --max-step, and the language term by no more than --max-beta-step;
  - the fitter's sanity check passes and there are at least 20 seats of counts;
  - the last adoption was at least --min-gap ago.
On adoption it writes site/data/calib_2026.json (the feed's publish step pushes it with the next update), keeps a dated copy in
tools/calib/history/, and logs what moved and which seats change hands or status (tools/calib/refit_log.md, .jsonl). Every run's
candidate is kept in tools/calib/runs/.
"""
import argparse, datetime, json, math, os, shutil, socket, subprocess, sys, time
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
C = os.path.join(ROOT, 'tools', 'calib'); FEED = os.path.join(ROOT, 'site', 'data', 'live', 'latest.json')
CAL = os.path.join(ROOT, 'site', 'data', 'calib_2026.json'); RUNS = os.path.join(C, 'runs'); HIST = os.path.join(C, 'history')
STATE = os.path.join(RUNS, 'state.json'); LOGMD = os.path.join(C, 'refit_log.md'); LOGJ = os.path.join(C, 'refit_log.jsonl')
NAME = {'LIB': 'Liberal', 'NAT': 'National', 'ALP': 'Labor', 'GRN': 'Greens', 'ONP': 'One Nation', 'IND': 'independent', 'VSP': 'Socialists'}


def now_utc(): return datetime.datetime.now(datetime.timezone.utc)
def stamp(): return now_utc().strftime('%Y%m%dT%H%M%SZ')
def mel(t):
    """A time as Melbourne sees it ('Fri 4 Dec 7:44 pm'), from a datetime or an ISO string."""
    try:
        from zoneinfo import ZoneInfo
        tz = ZoneInfo('Australia/Melbourne')
    except Exception:
        tz = datetime.timezone(datetime.timedelta(hours=11))
    try:
        d = t if isinstance(t, datetime.datetime) else datetime.datetime.fromisoformat(str(t).replace('Z', '+00:00'))
        d = d.astimezone(tz); return d.strftime('%a %d %b ') + d.strftime('%I:%M %p').lstrip('0').lower()
    except Exception:
        return str(t)
def say(*a): print(time.strftime('%H:%M'), *a, flush=True)
def load(p, default=None):
    try: return json.load(open(p))
    except Exception: return default


def basis(feed):
    """What the refit learns from: the two-candidate votes counted by booth, and the number of full distributions published."""
    tcp = 0; dop = 0
    for c in feed.get('contests', {}).values():
        if c.get('dop') or c.get('final_pair'): dop += 1
        for b in (c.get('booths') or {}).values(): tcp += sum((b.get('tcp') or {}).values())
    return tcp, dop


def due(a, st, feed):
    tcp, dop = basis(feed); last = st.get('last_run_at'); gap = (now_utc() - datetime.datetime.fromisoformat(last)).total_seconds() if last else 1e9
    grow = (tcp - st.get('last_tcp', 0)) / max(1, st.get('last_tcp', 0)) if st.get('last_tcp') else 1.0
    if a.force: return 'forced'
    if dop > st.get('last_dop', 0): return f'{dop - st.get("last_dop", 0)} new distribution(s) of preferences'
    if gap >= a.min_gap and grow >= a.min_growth: return f'{gap / 60:.0f} min since the last refit, two-candidate counts up {100 * grow:.1f}%'
    if gap >= a.fast_gap and grow >= a.fast_growth: return f'two-candidate counts up {100 * grow:.1f}% in {gap / 60:.0f} min'
    return None


def free_port(pref):
    for port in [pref] + list(range(pref + 1, pref + 40)):
        with socket.socket() as s:
            try: s.bind(('127.0.0.1', port)); return port
            except OSError: continue
    raise RuntimeError('no free port')


def node_bin():
    """node, wherever Homebrew or the installer put it (count.sh may start without Homebrew on the PATH)."""
    for p in (shutil.which('node'), '/opt/homebrew/bin/node', '/usr/local/bin/node'):
        if p and os.path.exists(p): return p
    raise RuntimeError('node not found: install it (brew install node)')


def run_fit(a, tag):
    os.makedirs(RUNS, exist_ok=True)
    feed = os.path.join(RUNS, f'feed_{tag}.json'); shutil.copyfile(FEED, feed)
    cand = os.path.join(RUNS, f'candidate_{tag}.json'); imp = os.path.join(RUNS, f'impact_{tag}.json')
    r = subprocess.run([sys.executable, os.path.join(C, 'make_fitpage.py')], cwd=ROOT, capture_output=True, text=True)
    if r.returncode: raise RuntimeError('make_fitpage failed: ' + r.stderr[-300:])
    port = free_port(a.port); env = dict(os.environ, CALIB_PORT=str(port))
    srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(port), '--bind', '127.0.0.1', '--directory', os.path.join(ROOT, 'site')], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        time.sleep(1.5)
        r = subprocess.run([node_bin(), os.path.join(C, 'calib_fit.mjs'), feed, cand], cwd=ROOT, env=env, capture_output=True, text=True, timeout=900)
        if r.returncode or not os.path.exists(cand): raise RuntimeError('calib_fit failed: ' + (r.stderr or r.stdout)[-400:])
        return feed, cand, imp, port, env, srv
    except Exception:
        srv.terminate(); raise


def cells(cal):
    return {(s, d): f for s, row in (cal or {}).get('multipliers', {}).items() for d, f in row.items()}


def judge(a, cur, cnd):
    D = cnd['diagnostics']; cv = D['cv']; lam = str(D['lambda']); why = []
    allbeat = all(v['refit'] < v['current'] for v in cv.values()); gain = cv[lam]['current'] - cv[lam]['refit']
    if not allbeat: why.append('does not beat the current calibration at every smoothing setting')
    if gain < a.margin: why.append(f'gain {gain:.3f} below the {a.margin} margin')
    if (D.get('sanityMaxDiff') or 0) > 1e-4: why.append(f'sanity check off by {D["sanityMaxDiff"]:.1e}')
    if (D.get('tcpSeats', 0) + D.get('dopSeats', 0)) < 20: why.append('fewer than 20 seats of counts')
    A, B = cells(cur), cells(cnd); worst = (1.0, None)
    for k in set(A) | set(B):
        r = B.get(k, 1.0) / A.get(k, 1.0); r = max(r, 1 / r)
        if r > worst[0]: worst = (r, k)
    if worst[0] > a.max_step: why.append(f'{worst[1][0]}->{worst[1][1]} moves by a factor of {worst[0]:.2f} (limit {a.max_step})')
    db = abs((cnd.get('local') or {}).get('beta', 0) - (cur.get('local') or {}).get('beta', 0)) if cur else 0
    if db > a.max_beta_step: why.append(f'language term moves {db:.2f} (limit {a.max_beta_step})')
    same = lambda k: (k[1] == 'NAT' and B.get((k[0], 'LIB')) == B.get(k) and A.get((k[0], 'LIB')) == A.get(k)) or (k[0] == 'NAT' and B.get(('LIB', k[1])) == B.get(k) and A.get(('LIB', k[1])) == A.get(k))
    moved = sorted(((k, A.get(k, 1.0), B.get(k, 1.0)) for k in set(A) | set(B) if not same(k) and abs(math.log(B.get(k, 1.0) / A.get(k, 1.0))) >= 0.05), key=lambda x: -abs(math.log(x[2] / x[1])))   # Nationals folded into the Liberals where they move together
    return why, {'cv': cv, 'lambda': D['lambda'], 'gain': round(gain, 4), 'cur': round(cv[lam]['current'], 4), 'new': round(cv[lam]['refit'], 4), 'maxStep': round(worst[0], 3), 'beta': [(cur.get('local') or {}).get('beta') if cur else None, (cnd.get('local') or {}).get('beta')], 'moved': moved}


def fmt_seat(c):
    a, z = c['before'], c['after']; w = lambda x: f'{NAME.get(x["pair"][0][0], x["pair"][0][0])} {x["pair"][0][2]:.1f} v {NAME.get(x["pair"][1][0], x["pair"][1][0])}'
    tags = [t for t, on in (('changes hands', c['winnerChanges']), ('final two changes', c['pairChanges'] and not c['winnerChanges']), (f'{a["status"]} -> {z["status"]}', c['statusChanges'])) if on]
    return f'{c["seat"]}: {w(a)} -> {w(z)}' + (f' ({"; ".join(tags)})' if tags else '')


def log(entry, lines):
    with open(LOGJ, 'a') as fh: fh.write(json.dumps(entry) + '\n')
    with open(LOGMD, 'a') as fh: fh.write('\n'.join(lines) + '\n\n')
    for l in lines: say(l)


def check(a):
    st = load(STATE, {}); feed = load(FEED)
    if not feed or not feed.get('contests'): say('no feed yet'); return
    reason = due(a, st, feed)
    if not reason: say('count has not moved enough since the last refit; nothing to do'); return
    tag = stamp(); say(f'refit due ({reason}); fitting on the feed to {feed.get("fetched_at")}')
    srv = None
    try:
        feedcopy, cand, imp, port, env, srv = run_fit(a, tag)
        cur, cnd = load(CAL), load(cand); why, info = judge(a, cur, cnd)
        tcp, dop = basis(load(feedcopy)); st.update(last_run_at=now_utc().isoformat(), last_tcp=tcp, last_dop=dop)
        last_adopt = st.get('last_adopt_at'); since = (now_utc() - datetime.datetime.fromisoformat(last_adopt)).total_seconds() if last_adopt else 1e9
        if not why and since < a.min_gap: why.append(f'adopted {since / 60:.0f} min ago (at most one adoption per {a.min_gap // 60} min)')
        head = f'- {mel(now_utc())} Melbourne (feed to {mel(cnd.get("data_fetched_at"))}; {cnd["diagnostics"]["tcpSeats"]} two-candidate counts, {cnd["diagnostics"]["dopSeats"]} distributions)'
        err = f'out-of-sample error {info["cur"]:.3f} -> {info["new"]:.3f} (smoothing {info["lambda"]})'
        mv = ', '.join(f'{s}->{d} {x:.2f}->{y:.2f}' for (s, d), x, y in info['moved'][:12]) or 'no flow moves by 5% or more'
        entry = {'at': now_utc().isoformat(), 'feed': cnd.get('data_fetched_at'), 'candidate': os.path.relpath(cand, ROOT), 'reason': reason, **{k: v for k, v in info.items() if k != 'moved'}, 'moved': [[f'{s}->{d}', x, y] for (s, d), x, y in info['moved']]}
        if why:
            entry.update(adopted=False, why=why); log(entry, [head, f'  NOT adopted: {"; ".join(why)}', f'  {err}'])
            os.remove(feedcopy)   # keep the candidate; the feed copy only for refits that were adopted (or would have been)
        else:
            r = subprocess.run([node_bin(), os.path.join(C, 'calib_impact.mjs'), feedcopy, cand, imp], cwd=ROOT, env=env, capture_output=True, text=True, timeout=900)
            impact = load(imp) if r.returncode == 0 else None
            seats = [fmt_seat(c) for c in (impact or {}).get('changes', [])]
            flips = [c for c in (impact or {}).get('changes', []) if c['winnerChanges']]
            tot = (impact or {}).get('totals', {})
            lines = [head, ('  WOULD ADOPT (dry run)' if a.dry_run else '  ADOPTED') + f': {err}', f'  flows moved: {mv}']
            if impact: lines.append(f'  seats: {json.dumps(tot.get("before"))} -> {json.dumps(tot.get("after"))}' + (f'; CHANGE HANDS: {", ".join(c["seat"] for c in flips)}' if flips else '; no seat changes hands'))
            else: lines.append('  (impact check failed: ' + (r.stderr or r.stdout)[-200:] + ')')
            lines += [f'    {s}' for s in seats]
            if not a.dry_run:
                os.makedirs(HIST, exist_ok=True)
                if cur and not os.listdir(HIST): shutil.copyfile(CAL, os.path.join(HIST, f'calib_{(cur.get("fitted_at") or "before").replace(":", "")}.json'))
                shutil.copyfile(cand, os.path.join(HIST, f'calib_{cnd["fitted_at"].replace(":", "")}.json'))
                tmp = CAL + '.new'; shutil.copyfile(cand, tmp); os.replace(tmp, CAL); st['last_adopt_at'] = now_utc().isoformat()
            entry.update(adopted=not a.dry_run, dryRun=a.dry_run, totals=tot, changes=(impact or {}).get('changes'))
            log(entry, lines)
        if not a.dry_run: json.dump(st, open(STATE, 'w'), indent=1)
    except Exception as e:
        say('refit failed:', str(e)[-500:])
    finally:
        if srv: srv.terminate()
        fit = os.path.join(ROOT, 'site', 'index_fit.html')
        if os.path.exists(fit): os.remove(fit)


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--once', action='store_true'); ap.add_argument('--force', action='store_true'); ap.add_argument('--dry-run', action='store_true')
    ap.add_argument('--every', type=int, default=10, help='minutes between checks')
    ap.add_argument('--min-gap', type=int, default=3600, help='seconds: refit at most this often unless the counts jump; also the minimum gap between adoptions')
    ap.add_argument('--fast-gap', type=int, default=1200); ap.add_argument('--fast-growth', type=float, default=0.02); ap.add_argument('--min-growth', type=float, default=0.002)
    ap.add_argument('--margin', type=float, default=0.01, help='points of out-of-sample average error the refit must win by')
    ap.add_argument('--max-step', type=float, default=2.0); ap.add_argument('--max-beta-step', type=float, default=0.15); ap.add_argument('--port', type=int, default=8799)
    a = ap.parse_args()
    while True:
        check(a)
        if a.once: break
        time.sleep(60 * a.every)
