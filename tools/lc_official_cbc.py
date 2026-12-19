"""The VEC's upper-house distributions of preferences -> the site's count-by-count format.

One step per candidate excluded or surplus passed on (the VEC splits each into several counts by transfer value; the
step keeps the count range), plus one per candidate elected. Values are group totals in quotas.

  python3 tools/lc_official_cbc.py past
      every region, 2006-2022, from data/vic<year>/lc_dop.csv + lc_candidates.csv + lc_contests.csv
      -> site/data/lc_cbc.json.gz  {election_id: {region_id: B}}; groups keyed by ballot letter, with names and parties
  python3 tools/lc_official_cbc.py 2026 <dir with "<Region> Region-Distribution of Preferences.xls">
      -> site/data/live/lc_official.json; groups keyed like the projection (party code, or OTH:<letter or name>), so the
         live pages' names and colours work unchanged; candidates from site/data/lc_nominations_2026.json
Run from the project root. Each region's elected members are checked against the VEC's own list (2026: lc_latest.json;
earlier years: the 'elected' flags in the distribution itself).
"""
import sys, os, re, json, glob, gzip, datetime
import pandas as pd
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

SPECIAL = ('Exhausted', 'TOTAL', 'Gain/Loss')
DESC = re.compile(r'^(Exclusion|Surplus) of (.+?),? (?:[\d,]+) ballot papers')
ck = lambda sn, gv='': re.sub(r'[^a-z]', '', sn.lower()) + '|' + re.sub(r'[^a-z]', '', gv.lower())


def title(w):
    w = re.sub(r"(^|[\s\-'’])(\w)", lambda m: m.group(1) + m.group(2).upper(), w.lower())
    return re.sub(r'\bMc(\w)', lambda m: 'Mc' + m.group(1).upper(), w)


def label(col):
    sn, _, gv = col.partition(',')
    return f'{gv.strip()} {title(sn.strip())}'.strip()


def build(d, Q, look):
    """d: one region's long distribution (count_no, description, column, progressive_total, elected);
    look: candidate column -> group key"""
    PT = d.pivot_table(index='count_no', columns='column', values='progressive_total', aggfunc='first').sort_index().ffill().fillna(0)
    N = int(PT.index.max())
    desc = d.groupby('count_no').description.first()
    cands = [c for c in PT.columns if c not in SPECIAL]
    missing = [c for c in cands if not look.get(c)]
    if missing:
        raise ValueError(f'no group for {missing[:3]}')
    key = lambda c: look[c]
    keys = sorted({key(c) for c in cands})
    status = {c: 'in' for c in cands}
    nel = {k: 0 for k in keys}
    el, el_at = [], {}
    if 'elected' in d:
        for _, r in d[d.elected.notna() & (d.elected != 0)].iterrows():
            el_at.setdefault(int(r.count_no), []).append(r['column'])

    def gval(n, k):
        return (sum(PT.at[n, c] for c in cands if key(c) == k) - Q * nel[k]) / Q

    def snap(n):
        q = {}
        for k in keys:
            v = gval(n, k)
            alive = any(status[c] == 'in' and key(c) == k for c in cands)
            q[k] = None if (not alive and v < 0.0005) else round(float(max(v, 0)), 4)
        return {'q': q, 'el': list(el), 'ex': round(float(PT.at[n, 'Exhausted'] / Q), 4) if 'Exhausted' in PT else 0.0}

    snaps, steps, elc = [snap(1)], [], []
    snapn, scol = [1], []   # the VEC count behind each snapshot; the candidate behind each step

    def elect(n):
        for c in sorted(el_at.get(n, []), key=lambda c: -PT.at[n, c]):
            if status[c] == 'el':
                continue
            k = key(c); before = gval(n, k)
            status[c] = 'el'; nel[k] += 1; el.append(k)
            steps.append(['quota' if PT.at[n, c] >= Q else 'fill', k, round(float(before), 3), label(c), n, n]); snaps.append(snap(n)); snapn.append(n); scol.append(c)
            elc.append(c)

    elect(1)
    n = 2
    while n <= N:
        m = DESC.match(str(desc.get(n, '')))
        if not m:
            n += 1; continue
        kind, who = m.group(1), m.group(2).strip()
        b = n
        while b + 1 <= N:
            m2 = DESC.match(str(desc.get(b + 1, '')))
            if not (m2 and m2.group(1) == kind and m2.group(2).strip() == who):
                break
            b += 1
        c = next((x for x in cands if x == who), None) or next(x for x in cands if x.startswith(who))
        k = key(c)
        qv = (PT.at[n - 1, c] - (Q if kind == 'Surplus' else 0)) / Q
        if kind == 'Exclusion':
            status[c] = 'out'
        steps.append(['exclude' if kind == 'Exclusion' else 'surplus', k, round(float(qv), 6), label(c), n, b]); snaps.append(snap(b)); snapn.append(b); scol.append(c)
        for x in range(n, b + 1):
            elect(x)
        n = b + 1
    elect(N)
    elected_cols = elc
    # candidate detail (loaded by the site only when asked for): ballot order, each candidate's votes at every snapshot,
    # the snapshot each was excluded / elected at, and the candidate behind each step
    ballot = [c for c in d['column'].unique() if c in status]
    ix = {c: i for i, c in enumerate(ballot)}
    cx, ce = [None] * len(ballot), [None] * len(ballot)
    for i, (st, c) in enumerate(zip(steps, scol)):
        if st[0] == 'exclude': cx[ix[c]] = i + 1
        elif st[0] in ('quota', 'fill'): ce[ix[c]] = i + 1
    assert len(snapn) == len(snaps)
    cand = {'cands': [[key(c), label(c)] for c in ballot], 'cv': [[int(round(float(PT.at[n, c]))) for c in ballot] for n in snapn], 'cx': cx, 'ce': ce, 'sc': [ix[c] for c in scol]}
    return {'snaps': snaps, 'steps': steps, 'quota': Q, 'elected': el, 'exhausted': snaps[-1]['ex'], 'official': True, 'counts': N, '_cand': cand}, elected_cols


def past(out='site/data/lc_cbc.json.gz'):
    from src.parties import canon_from_name
    res, cand = {}, {}
    for y in (2006, 2010, 2014, 2018, 2022):
        eid = f'vic{y}'
        D = pd.read_csv(f'data/{eid}/lc_dop.csv'); C = pd.read_csv(f'data/{eid}/lc_candidates.csv'); K = pd.read_csv(f'data/{eid}/lc_contests.csv')
        res[eid] = {}
        for rid, d in D.groupby('contest_id'):
            c = C[(C.contest_id == rid) & (C.is_atl != 1)]
            look, groups = {}, {}
            for r in c.itertuples():
                g = str(r.group) if pd.notna(r.group) and str(r.group) not in ('', 'UG', 'nan') else None
                k = g or 'UG:' + r.name
                look[r.name] = k
                party = r.party if isinstance(r.party, str) and r.party else canon_from_name(r.party_name or '') if isinstance(r.party_name, str) else 'IND'
                groups.setdefault(k, {'name': (r.party_name if isinstance(r.party_name, str) and r.party_name else (label(r.name) if not g else f'Group {g}')),
                                      'party': party or 'OTH', **({'ungrouped': True} if not g else {})})
            Q = int(K[K.contest_id == rid].quota.iloc[0])
            try:
                B, ecols = build(d, Q, look)
            except Exception as e:
                print(f'  {eid} {rid}: FAILED {e}'); continue
            B['groups'] = {k: v for k, v in groups.items() if k in B['snaps'][0]['q']}
            ok = len(B['elected']) == 5
            print(f'{eid} {rid}: {B["counts"]} counts -> {len(B["steps"])} steps; elected ' + ', '.join(f"{label(c)} ({groups[look[c]]['party']})" for c in ecols) + ('' if ok else '  <-- CHECK'))
            cand.setdefault(eid, {})[rid] = B.pop('_cand')
            res[eid][rid] = B
    with gzip.open(out, 'wt') as f:
        json.dump(res, f, separators=(',', ':'))
    print('wrote', out, os.path.getsize(out), 'bytes')
    out2 = out.replace('lc_cbc', 'lc_cbc_cand')
    with gzip.open(out2, 'wt') as f:
        json.dump(cand, f, separators=(',', ':'))
    print('wrote', out2, os.path.getsize(out2), 'bytes')


def y2026(src, out='site/data/live/lc_official.json'):
    from src.load_lc import parse_distribution
    from src.load_vec import slug
    live = json.load(open('site/data/live/lc_latest.json'))
    noms = json.load(open('site/data/lc_nominations_2026.json'))
    res = {'generated': datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%MZ'), 'source': 'VEC distribution of preferences', 'regions': {}}
    files = sorted(glob.glob(os.path.join(src, '*Distribution of Preferences*.xls*')))
    if len(files) != 8:
        print(f'WARNING: {len(files)} distribution files (expected 8)')
    for p in files:
        region = os.path.basename(p).split('-Distribution')[0].replace(' Region', '')
        rid = f'vicr-{slug(region)}'
        groups = live['regions'][rid]['groups']
        gk = {(g.get('letter') or 'UG:' + g['name']): (g['party'] if g['party'] != 'OTH' else 'OTH:' + (g.get('letter') or g['name'])) for g in groups}
        cmap = {}
        for g in noms['regions'][rid]:
            for c in g['candidates']:
                k = gk.get(g['letter']) if g.get('letter') else next((v for kk, v in gk.items() if kk.startswith('UG:') and ck(*(kk[3:].split(',', 1) + [''])[:2]) == ck(c['surname'], c.get('given', ''))), None)
                cmap[ck(c['surname'], c.get('given', ''))] = k
        meta, d = parse_distribution(p, 'vic2026', rid)
        look = {}
        for col in d['column'].unique():
            if col in SPECIAL:
                continue
            sn, _, gv = col.partition(',')
            k = cmap.get(ck(sn, gv.strip()))
            if not k:   # given names written differently: a unique surname will do
                m = [v for kk, v in cmap.items() if kk.split('|')[0] == ck(sn).split('|')[0]]
                k = m[0] if len(set(m)) == 1 else None
            look[col] = k
        # a column we can't match (e.g. a candidate the VEC lists under one name): columns are in ballot order, so take the
        # group of its neighbours when both sides agree
        cols = [c for c in d['column'].unique() if c not in SPECIAL]
        for i, col in enumerate(cols):
            if not look.get(col):
                prv = next((look[c] for c in reversed(cols[:i]) if look.get(c)), None)
                nxt = next((look[c] for c in cols[i + 1:] if look.get(c)), None)
                if prv and prv == nxt:
                    look[col] = prv; print(f'  {region}: {col!r} placed in {prv} by its neighbours on the ballot')
        B, ecols = build(d, meta['quota'], look)
        B.update({k: meta.get(k) for k in ('formal', 'informal', 'vacancies')})
        want = [m['name'] for m in live['regions'][rid].get('elected_members', [])]
        got = [label(c) for c in ecols]
        same = [ck(*w.split(',', 1)) if ',' in w else w for w in want] == [ck(*c.split(',', 1)) for c in ecols]
        print(f'{region}: {B["counts"]} counts -> {len(B["steps"])} steps; elected {got} | VEC page {want} | {"MATCH" if same else "CHECK ORDER/NAMES"}')
        res.setdefault('cand', {})[rid] = B.pop('_cand')
        res['regions'][rid] = {'base': B}
    cand = res.pop('cand', {})
    json.dump(res, open(out, 'w'), separators=(',', ':'))
    print('wrote', out, os.path.getsize(out), 'bytes')
    out2 = out.replace('lc_official', 'lc_official_cand')
    json.dump({'generated': res['generated'], 'regions': cand}, open(out2, 'w'), separators=(',', ':'))
    print('wrote', out2, os.path.getsize(out2), 'bytes')


if __name__ == '__main__':
    if sys.argv[1] == 'past':
        past(*sys.argv[2:3])
    else:
        y2026(*sys.argv[2:4])
