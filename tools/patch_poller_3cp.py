"""Patch live/vec_live.py (30 Nov 2026): read the VEC's three-candidate-preferred (3CP) counts.
Where a district page links '3CP results by voting centre' (an .xlsx under /-/media/), fetch it and record, per booth:
  b['tcp3']      the 3CP count {candidate_id: votes}       (real ballots, after the other candidates' preferences)
  b['tcp3_fp']   those booths' first preferences for the three
  b['tcp3_flow'] the preference flows to each of the three
and per contest c['tcp3'] = {'cands': [3 ids], 'printed': 'dd/mm/yyyy h:mm PM', 'href': ..., 'total': {...}, 'flows': {...}, 'booths': n}.
The xlsx's address changes when the VEC updates it, so it is part of the page signature (a new file forces a full read).
Standard library only (zipfile + xml), like the rest of the poller; any failure leaves the feed exactly as before."""
import sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
def rep(old, new, n=1):
    global s
    c = s.count(old); assert c == n, (old[:90], c); s = s.replace(old, new)

# 1. a binary fetch beside get()
rep("""    def get(self, path):
        \"\"\"Return the page HTML, or None if it could not be fetched (errors are logged, not raised).\"\"\"""",
"""    def get_bytes(self, path):
        \"\"\"Return a file's bytes (the 3CP .xlsx), or None. Same retries and politeness as get().\"\"\"
        if self.fixtures is not None:
            return None
        url = self.url(path)
        for attempt, wait in enumerate([0, 8, 20]):
            if wait:
                time.sleep(wait)
            try:
                req = urllib.request.Request(url, headers={'User-Agent': UA, 'Accept': '*/*'})
                with urllib.request.urlopen(req, timeout=40) as r:
                    data = r.read()
                    self.n_fetch += 1
                    time.sleep(self.delay)
                    return data
            except urllib.error.HTTPError as e:
                self.log(f'  HTTP {e.code} {url} (attempt {attempt + 1})')
                if e.code == 404:
                    break
            except Exception as e:  # noqa
                self.log(f'  {type(e).__name__}: {e} {url} (attempt {attempt + 1})')
        self.n_err += 1
        self.errors.append(url)
        return None

    def get(self, path):
        \"\"\"Return the page HTML, or None if it could not be fetched (errors are logged, not raised).\"\"\"""")

# 2. xlsx reader + 3CP sheet parser, before scrape_district
rep("# ---------------------------------------------------------------- one district\n",
'''# ---------------------------------------------------------------- the 3CP spreadsheet
def xlsx_rows(data):
    """First worksheet of an .xlsx as a list of rows (lists; None for empty cells). Standard library only."""
    import io, zipfile
    import xml.etree.ElementTree as ET
    ns = {'m': 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
    z = zipfile.ZipFile(io.BytesIO(data))
    shared = []
    if 'xl/sharedStrings.xml' in z.namelist():
        for si in ET.fromstring(z.read('xl/sharedStrings.xml')).findall('m:si', ns):
            shared.append(''.join(t.text or '' for t in si.iter('{%s}t' % ns['m'])))
    sheets = sorted(n for n in z.namelist() if re.match(r'xl/worksheets/sheet\\d+\\.xml$', n))
    root = ET.fromstring(z.read(sheets[0]))
    def col(ref):
        n = 0
        for ch in re.match(r'[A-Z]+', ref).group(0):
            n = n * 26 + ord(ch) - 64
        return n - 1
    rows = []
    for r in root.iter('{%s}row' % ns['m']):
        row = []
        for c in r.findall('m:c', ns):
            i = col(c.get('r')); t = c.get('t'); v = c.find('m:v', ns); val = None
            if t == 's' and v is not None:
                val = shared[int(v.text)]
            elif t == 'inlineStr':
                val = ''.join(x.text or '' for x in c.iter('{%s}t' % ns['m']))
            elif v is not None and v.text is not None:
                try:
                    f_ = float(v.text); val = int(f_) if f_.is_integer() else f_
                except ValueError:
                    val = v.text
            while len(row) <= i:
                row.append(None)
            row[i] = val
        rows.append(row)
    return rows

TCP3_SPECIAL = {'absent': 'absent', 'mav': 'marked_as_voted', 'postal': 'postal', 'provisional': 'provisional'}
TCP3_SKIP = ('total ', 'percentage of')

def parse_tcp3(rows, cand_ids):
    """The VEC's 3CP summary sheet -> (three candidate ids, {label: {'fp', 'flow', 'tcp3', 'informal', 'total'}}, printed).
    Each place has three rows: 'First preferences', 'Preference flows', '3CP' (the last with informal and total votes);
    rows not yet counted are empty and are left out."""
    printed = next((re.sub(r'^Print Date/Time:\\s*', '', str(r[0])) for r in rows if r and isinstance(r[0], str) and r[0].startswith('Print Date')), None)
    hdr = next((r for r in rows if r and sum(1 for x in r if isinstance(x, str) and x in cand_ids) >= 3), None)
    if not hdr:
        return None, {}, printed
    cols = [(i, cand_ids[x]) for i, x in enumerate(hdr) if isinstance(x, str) and x in cand_ids][:3]
    out, cur = {}, None
    for r in rows:
        if not r or len(r) < 2:
            continue
        if r[0] not in (None, '') and r[1] == 'First preferences':
            cur = str(r[0]).strip()
        kind = {'First preferences': 'fp', 'Preference flows': 'flow', '3CP': 'tcp3'}.get(r[1])
        if not cur or not kind or cur.lower().startswith(TCP3_SKIP):
            continue
        vals = {cid: r[i] for i, cid in cols if i < len(r)}
        if not all(isinstance(v, (int, float)) for v in vals.values()):
            continue
        e = out.setdefault(cur, {})
        e[kind] = {k: int(v) for k, v in vals.items()}
        if kind == 'tcp3':
            n = len(cols) + 2
            e['informal'] = r[n] if n < len(r) and isinstance(r[n], (int, float)) else None
            e['total'] = r[n + 1] if n + 1 < len(r) and isinstance(r[n + 1], (int, float)) else None
    out = {k: v for k, v in out.items() if 'tcp3' in v and sum(v['tcp3'].values()) > 0}
    return [cid for _, cid in cols], out, printed


# ---------------------------------------------------------------- one district
''')

# 3. the 3CP link is part of the page signature
rep("""    page_sig = digest({'s': [summary.get(k) for k in ('formal', 'informal', 'total_votes', 'elected')], 'c': [c['votes'] for c in cands],
                       't': [r['votes'] for r in tcp_total], 'f': [r['votes'] for r in final]})""",
"""    m3 = re.search(r'href="([^"]+?\\.xlsx)"[^>]*>\\s*3CP results by voting centre', doc, flags=re.I)
    tcp3_href = html.unescape(m3.group(1)) if m3 else None
    page_sig = digest({'s': [summary.get(k) for k in ('formal', 'informal', 'total_votes', 'elected')], 'c': [c['votes'] for c in cands],
                       't': [r['votes'] for r in tcp_total], 'f': [r['votes'] for r in final], **({'x3': tcp3_href} if tcp3_href else {})})""")
rep("""        return pc.get('page_sig') or digest({'s': [pc.get(k) for k in ('formal', 'informal', 'total_votes', 'elected')], 'c': [x.get('fp_votes') for x in pc.get('candidates', [])],
                                             't': [r.get('votes') for r in pc.get('tcp_total', [])], 'f': [r.get('votes') for r in pc.get('final_pair', [])]})""",
"""        return pc.get('page_sig') or digest({'s': [pc.get(k) for k in ('formal', 'informal', 'total_votes', 'elected')], 'c': [x.get('fp_votes') for x in pc.get('candidates', [])],
                                             't': [r.get('votes') for r in pc.get('tcp_total', [])], 'f': [r.get('votes') for r in pc.get('final_pair', [])],
                                             **({'x3': (pc.get('tcp3') or {}).get('href')} if (pc.get('tcp3') or {}).get('href') else {})})""")

# 4. read the 3CP sheet after the distribution, before the pair
rep("""    # the two-candidate-preferred pair: from the final table if published, else the 2CP table's two candidates""",
"""    tcp3 = None
    if tcp3_href:
        try:
            x = f.get_bytes(tcp3_href)
            if x is None and prev_c and (prev_c.get('tcp3') or {}).get('href') == tcp3_href:   # not fetched this time: keep the last good read
                tcp3 = json.loads(json.dumps(prev_c['tcp3']))
                for bid, ob in prev_b.items():
                    if bid in booths:
                        for k in ('tcp3', 'tcp3_fp', 'tcp3_flow'):
                            if ob.get(k):
                                booths[bid][k] = dict(ob[k])
            elif x:
                ids3, places, printed = parse_tcp3(xlsx_rows(x), cand_ids)
                if ids3 and len(ids3) == 3:
                    byname = {b_['name'].lower(): bid for bid, b_ in booths.items()}
                    tot, flows, n = {i: 0 for i in ids3}, {i: 0 for i in ids3}, 0
                    for label, e in places.items():
                        lk = label.lower()
                        bid = byname.get(lk) or (f'{cid}-{TCP3_SPECIAL[lk]}' if lk in TCP3_SPECIAL else None) or byname.get(lk.replace('other early votes', 'other early votes'))
                        if bid is None and lk == 'other early votes':
                            bid = f'{cid}-early-{slug(label)}'
                        if bid is None:
                            log(f'  3CP {dslug}: no booth for {label!r}'); continue
                        b = booths.get(bid) or booths.setdefault(bid, {'booth_id': bid, 'name': label, 'type': 'ordinary', 'fp': {}, 'informal': None, 'total': None, 'tcp': {}, 'reported': False})
                        b['tcp3'] = e['tcp3']; b['tcp3_fp'] = e.get('fp', {}); b['tcp3_flow'] = e.get('flow', {})
                        for i in ids3:
                            tot[i] += e['tcp3'].get(i, 0); flows[i] += e.get('flow', {}).get(i, 0)
                        n += 1
                    tcp3 = {'cands': ids3, 'printed': printed, 'href': tcp3_href, 'total': tot, 'flows': flows, 'booths': n}
        except Exception as e:  # noqa: never let the 3CP sheet stop the district
            log(f'  3CP {dslug}: {type(e).__name__}: {e}')
    # the two-candidate-preferred pair: from the final table if published, else the 2CP table's two candidates""")
rep("""            'pages': {'district': path, 'fp': fp_path, 'tcp': tcp_path, 'dist': dist_path}, 'vec_updated': lu if complete else None, 'page_sig': page_sig, 'full_at': int(time.time())}""",
"""            'pages': {'district': path, 'fp': fp_path, 'tcp': tcp_path, 'dist': dist_path, **({'tcp3': tcp3_href} if tcp3_href else {})}, 'vec_updated': lu if complete else None, 'page_sig': page_sig, 'full_at': int(time.time()),
            **({'tcp3': tcp3} if tcp3 else {})}""")

# 5. change detection sees the 3CP figures
rep("sig = digest({k: c.get(k) for k in ('enrolment', 'formal', 'informal', 'total_votes', 'elected', 'candidates', 'final_pair', 'tcp_total', 'dop')})",
    "sig = digest({k: c.get(k) for k in ('enrolment', 'formal', 'informal', 'total_votes', 'elected', 'candidates', 'final_pair', 'tcp_total', 'dop', 'tcp3')})")
rep("bs = digest({'fp': b['fp'], 'tcp': b['tcp'], 'informal': b['informal'], 'total': b['total']})",
    "bs = digest({'fp': b['fp'], 'tcp': b['tcp'], 'informal': b['informal'], 'total': b['total'], **({'tcp3': b['tcp3']} if b.get('tcp3') else {})})")
open(p, 'w', encoding='utf-8').write(s); print('patched')
