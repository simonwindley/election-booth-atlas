"""Patch live/vec_live.py for the VEC's declared upper-house region pages (17 Dec 2026).

Once a region is declared the VEC replaces the page: an 'Elected members' list ('1st elected: SURNAME, Given' + party), a
candidate-level first-preference table (Candidate | Party | 1st pref. votes | %), no group table, no voting-centre page.
The old parser read none of that: groups [], booths {}, elected 's'.

After this patch, for a declared region:
  - elected_members: [{order, name, party_name, party, group_id}] in the order elected; declared: True
  - groups: rebuilt by adding up each group's candidates (candidates matched to groups through site/data/lc_nominations_2026.json);
    atl / btl are None (the declared page doesn't split them)
  - booths: kept from the last provisional count that had them (VEC no longer publishes the page); booths_as_at says when
Usage: python3 live/patch_lc_declared_20261217.py [path/to/vec_live.py]   (backs up to live/vec_live_pre_lcdeclared_20261217.py)
"""
import sys, os, shutil
p = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), 'vec_live.py')
s = open(p).read()
if 'def parse_elected_members' in s:
    sys.exit('already patched: ' + p)

NEW_FUNCS = r'''

# ---- declared upper-house regions (added 17 Dec 2026): elected members and candidate-level first preferences
LC_OUT_DIR = None   # set by lc_sweep, so scrape_region can find the last snapshot with booths


def parse_elected_members(doc, text=''):
    """'<b>1st elected: BROOKS, Steve</b><br><em>Liberal</em>' -> [{order, name, party_name}] (from the page's HTML; the text as a fallback)"""
    m = re.findall(r'<b>\s*(\d+)(?:st|nd|rd|th) elected:\s*([^<]+?)\s*</b>\s*(?:<br\s*/?>\s*)*<em>\s*([^<]*?)\s*</em>', doc or '', re.I)
    if not m:
        m = re.findall(r'(\d+)(?:st|nd|rd|th) elected:\s*([^\n]+?)\s*\n+\s*([^\n]+?)\s*(?:\n|$)', text or '')
    return [{'order': int(n), 'name': html.unescape(nm).strip(), 'party_name': html.unescape(pt).strip()} for n, nm, pt in m]


def parse_candidate_fp_table(tables):
    """Declared region page: Candidate | Party | 1st pref. votes | % of 1st pref. votes"""
    for t in tables:
        if not t or len(t[0]) < 3:
            continue
        hdr = [h.lower().strip() for h in t[0]]
        if not hdr[0].startswith('candidate') or not any('1st pref' in h for h in hdr):
            continue
        iv = next(i for i, h in enumerate(hdr) if '1st pref' in h and '%' not in h)
        ip = next((i for i, h in enumerate(hdr) if h.startswith('party')), 1)
        return [{'name': r[0].strip(), 'party_name': (r[ip] if ip < len(r) else '').strip(), 'votes': num(r[iv]) or 0}
                for r in t[1:] if r and r[0].strip() and iv < len(r)]
    return []


_LC_NOMS = None
def lc_noms():
    global _LC_NOMS
    if _LC_NOMS is None:
        try:
            _LC_NOMS = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'site', 'data', 'lc_nominations_2026.json')))['regions']
        except Exception:
            _LC_NOMS = {}
    return _LC_NOMS


def lc_template(rid, prev_r):
    """the last version of this region with groups and booths: the previous feed, else the newest snapshot that has them"""
    if prev_r and prev_r.get('groups') and prev_r.get('booths'):
        return prev_r
    if not LC_OUT_DIR:
        return None
    for snap in sorted(glob.glob(os.path.join(LC_OUT_DIR, 'snapshots', 'lc_*.json.gz')), reverse=True):
        try:
            r = json.load(gzip.open(snap, 'rt')).get('regions', {}).get(rid)
        except Exception:
            continue
        if r and r.get('groups') and r.get('booths'):
            return r
    return None


def _lc_key(name):
    sn, _, gv = name.partition(',')
    k = lambda x: re.sub(r'[^a-z]', '', x.lower())
    return k(sn) + '|' + k(gv)


def lc_candidate_group(rid, name, party_name, template):
    """(letter, group name) for a candidate on the declared page: through the nominations, else by party name"""
    tg = (template or {}).get('groups', [])
    for g in lc_noms().get(rid, []):
        for c in g['candidates']:
            if _lc_key(f"{c['surname']}, {c.get('given', '')}") == _lc_key(name) or (not c.get('given') and _lc_key(c['surname'] + ',') == _lc_key(name)):
                if g.get('letter'):
                    t = next((x for x in tg if x.get('letter') == g['letter']), None)
                    return g['letter'], (t['name'] if t else (party_name or g.get('name') or f"Group {g['letter']}"))
                return '', name
    t = next((x for x in tg if x.get('letter') and party_name and x['name'].strip().lower() == party_name.strip().lower()), None)
    return (t['letter'], t['name']) if t else ('', name)


def lc_groups_from_candidates(rid, cands, template, formal):
    """group rows in parse_group_table's shape, from the declared page's candidates"""
    rows, order = {}, []
    for c in cands:
        letter, gname = lc_candidate_group(rid, c['name'], c['party_name'], template)
        if gname not in rows:
            rows[gname] = {'letter': letter, 'name': gname, 'atl': None, 'btl': None, 'votes': 0, 'pct': '', 'quota': ''}
            order.append(gname)
        rows[gname]['votes'] += c['votes']
    qv = formal // 6 + 1 if formal else None
    out = sorted((rows[n] for n in order), key=lambda g: (g['letter'] == '', len(g['letter']), g['letter']))
    for g in out:
        if formal:
            g['pct'] = f"{100 * g['votes'] / formal:.2f}%"; g['quota'] = f"{g['votes'] / qv:.2f}"
    return out
'''

# 1. the new helpers, just before scrape_region
anchor = '\ndef scrape_region(f, rslug, path, election_id, log=print, prev_r=None):'
assert s.count(anchor) == 1
s = s.replace(anchor, NEW_FUNCS + '\n' + anchor, 1)

# 2. scrape_region: read the elected members; rebuild groups from candidates when the group table has gone
old = """    groups = parse_group_table(p.tables)
    gids, out_g = {}, []"""
new = """    groups = parse_group_table(p.tables)
    members = parse_elected_members(doc, p.text)
    declared = len(members) >= 5
    template = None
    if declared:
        summary['elected'] = '; '.join(m['name'] for m in members)
        if not groups:
            template = lc_template(rid, prev_r)
            groups = lc_groups_from_candidates(rid, parse_candidate_fp_table(p.tables), template, summary.get('formal'))
    gids, out_g = {}, []"""
assert s.count(old) == 1; s = s.replace(old, new, 1)

# 3. the page signature includes the members (so a declaration is a change)
old = "    page_sig = digest({'s': [summary.get(k) for k in ('formal', 'informal', 'total_votes', 'elected')], 'g': [(g['atl'], g['btl'], g['votes']) for g in groups]})"
assert s.count(old) == 1
s = s.replace(old, "    page_sig = digest({'s': [summary.get(k) for k in ('formal', 'informal', 'total_votes', 'elected')], 'g': [(g['atl'], g['btl'], g['votes']) for g in groups], 'm': members})", 1)

# 4. the return: elected members, declared, and booths kept from the last provisional count
old = """    return {'region_id': rid, 'name': rname, 'election_id': election_id, **summary, 'groups': out_g, 'booths': booths,
            'pages': {'region': path, 'vc': vc_path}, 'vec_updated': lu if complete else None, 'page_sig': page_sig, 'full_at': int(time.time())}"""
new = """    out = {'region_id': rid, 'name': rname, 'election_id': election_id, **summary, 'groups': out_g, 'booths': booths,
           'pages': {'region': path, 'vc': vc_path}, 'vec_updated': lu if complete else None, 'page_sig': page_sig, 'full_at': int(time.time())}
    if declared:
        canon_g = {g['name']: g for g in out_g}
        out['declared'] = True
        out['elected_members'] = []
        for m in members:
            letter, gname = lc_candidate_group(rid, m['name'], m['party_name'], template or prev_r)
            g = canon_g.get(gname)
            out['elected_members'].append({**m, 'party': canon_from_name(m['party_name']), 'group_id': g['group_id'] if g else None})
        if not booths:
            t = template or lc_template(rid, prev_r)
            if t:
                out['booths'] = json.loads(json.dumps(t.get('booths', {})))
                out['booths_as_at'] = t.get('booths_as_at') or t.get('vec_updated')
        out['vec_updated'] = out['vec_updated'] or 'declared'
    return out"""
assert s.count(old) == 1; s = s.replace(old, new, 1)

# 5. lc_sweep tells scrape_region where the snapshots are
old = "    links = region_links(index)\n    path = os.path.join(args.out, 'lc_latest.json')"
assert s.count(old) == 1
s = s.replace(old, "    links = region_links(index)\n    global LC_OUT_DIR\n    LC_OUT_DIR = args.out\n    path = os.path.join(args.out, 'lc_latest.json')", 1)

# imports
for mod in ('glob', 'gzip'):
    if not __import__('re').search(r'^import [^\n]*\b' + mod + r'\b', s, __import__('re').M):
        s = s.replace('\nimport ', f'\nimport {mod}\nimport ', 1)

bak = os.path.join(os.path.dirname(p), 'vec_live_pre_lcdeclared_20261217.py')
if not os.path.exists(bak):
    shutil.copy2(p, bak)
open(p, 'w').write(s)
print('patched', p, '| backup', bak)
