#!/usr/bin/env python3
"""Poll the VEC's state election result pages and write a compact live feed for the Booth Atlas.

Standard library only (urllib, html.parser, json, gzip) so it runs on a stock macOS python3.

What it fetches, per cycle:
  <base>                                   the election's results index -> list of district pages
  <base>/results-by-district/<d>-district-results
      summary (enrolment, formal, informal, total, elected member), first preferences by candidate,
      "votes after distribution of preferences" (the final two) when published
  .../<d>-district-results-by-voting-centre     first preferences by voting centre (+ early/postal/absent rows)
  .../<d>-2cp-results-by-voting-centre          two-candidate-preferred by voting centre
  .../<d>-results-distribution                  full distribution of preferences (after the count)
  (the three sub-pages are only fetched when the district page links to them)

What it writes (into --out, default site/data/live):
  latest.json           the whole picture now, with per-booth and per-district `updated_at`
                        stamps so the site can outline what changed since you last looked
  changes.json          a rolling log of what changed when (most recent first, capped)
  snapshots/<ts>.json.gz  every cycle's latest.json, for replaying the night afterwards
  status.json           last cycle's timings, fetch counts and errors
  lc_latest.json        the upper house: each region's first preferences by group (above/below the line, quotas) and by voting centre,
                        from <region index>/region-summary-page/<r>-region-results (+ ...-results-by-voting-centre)

Usage:
  python3 live/vec_live.py --base https://www.vec.vic.gov.au/results/state-election-results/2026-state-election-results
  python3 live/vec_live.py --loop 300            # re-poll every 5 minutes (after the previous cycle finishes)
  python3 live/vec_live.py --districts richmond,dandenong --once
  python3 live/vec_live.py --fixtures raw/vec/fixtures/2022_pages.json --election-id vic2022   # offline test
"""
import glob
import argparse, datetime, gzip, hashlib, html, importlib.util, json, os, re, sys, time
import urllib.request, urllib.error
from html.parser import HTMLParser

REFRESH_SECONDS = 900   # always re-read every district's voting-centre pages at least this often
DEFAULT_BASE = 'https://www.vec.vic.gov.au/results/2026-results/district-election-page'
UA = 'BoothAtlas live poller (personal research; contact via GitHub) python-urllib'
VOTE_TYPE_ROWS = {
    'absent votes': 'absent', 'early votes': 'early', 'marked as voted votes': 'marked_as_voted',
    'postal votes': 'postal', 'provisional votes': 'provisional', 'all votes votes': 'all_votes',
    'early declaration votes': 'early_declaration', 'hospital votes': 'hospital',
}
SKIP_ROWS = {'ordinary votes total', 'total', 'percentage of formal vote polled by candidate', '', '\xa0'}


# ---------------------------------------------------------------- party codes (shared with src/parties.py when present)
def _load_canon():
    here = os.path.dirname(os.path.abspath(__file__))
    p = os.path.join(here, '..', 'src', 'parties.py')
    if os.path.exists(p):
        spec = importlib.util.spec_from_file_location('parties', p)
        mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
        return mod.canon_from_name
    rules = [('one nation', 'ONP'), ('socialist', 'VSP'), ('green', 'GRN'), ('labor', 'ALP'), ('liberal democrat', 'LDP'),
             ('libertarian', 'LDP'), ('liberal', 'LIB'), ('national', 'NAT'), ('animal justice', 'AJP'), ('family first', 'FFP'),
             ('legalise cannabis', 'LCP'), ('shooters', 'SFF'), ('democratic labour', 'DLP'), ('reason', 'FRP'), ('freedom', 'FRP'),
             ('sustainable', 'SAP'), ('victorians party', 'AVP'), ('independent', 'IND')]
    def canon(name):
        n = (name or '').lower().strip()
        if not n:
            return 'IND'
        for k, v in rules:
            if k in n:
                return v
        return 'OTH'
    return canon

canon_from_name = _load_canon()


# ---------------------------------------------------------------- HTML helpers
class TableParser(HTMLParser):
    """Collects every <table> as a list of rows, each row a list of cell texts (entities decoded, whitespace collapsed).
    Also collects h1/h2/h3 headings and the text of the main content for the summary regexes."""
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.tables, self.headings, self.links = [], [], []
        self._row = self._cell = None
        self._table = None
        self._heading = None
        self._text = []
        self._skip = 0

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in ('script', 'style', 'nav', 'footer'):
            self._skip += 1
        if tag == 'table':
            self._table = []
        elif tag == 'tr' and self._table is not None:
            self._row = []
        elif tag in ('td', 'th') and self._row is not None:
            self._cell = []
        elif tag in ('h1', 'h2', 'h3'):
            self._heading = []
        elif tag == 'a' and a.get('href'):
            self.links.append((a.get('id') or '', a['href']))
        elif tag == 'br' and self._cell is not None:
            self._cell.append(' ')

    def handle_endtag(self, tag):
        if tag in ('script', 'style', 'nav', 'footer'):
            self._skip = max(0, self._skip - 1)
        if tag in ('td', 'th') and self._cell is not None:
            self._row.append(re.sub(r'\s+', ' ', ''.join(self._cell)).strip())
            self._cell = None
        elif tag == 'tr' and self._row is not None:
            if self._table is not None:
                self._table.append(self._row)
            self._row = None
        elif tag == 'table' and self._table is not None:
            self.tables.append(self._table); self._table = None
        elif tag in ('h1', 'h2', 'h3') and self._heading is not None:
            self.headings.append(re.sub(r'\s+', ' ', ''.join(self._heading)).strip()); self._heading = None

    def handle_data(self, data):
        if self._skip:
            return
        if self._cell is not None:
            self._cell.append(data)
        if self._heading is not None:
            self._heading.append(data)
        self._text.append(data)

    @property
    def text(self):
        return re.sub(r'[ \t\r\f\v]+', ' ', re.sub(r'\s*\n\s*', '\n', ''.join(self._text)))


def parse_html(doc):
    p = TableParser(); p.feed(doc); p.close()
    return p


def num(s):
    s = str(s).replace(',', '').strip()
    return int(s) if re.fullmatch(r'-?\d+', s) else None


def slug(s):
    return re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')


# ---------------------------------------------------------------- fetching
class Fetcher:
    def __init__(self, base, delay=0.8, fixtures=None, log=print):
        self.base = base.rstrip('/')
        self.host = re.match(r'https?://[^/]+', self.base).group(0)
        self.delay, self.log = delay, log
        self.fixtures = None
        if fixtures:
            self.fixtures = json.load(open(fixtures))
        self.n_fetch = self.n_err = 0
        self.errors = []
        self.last_404 = False

    def url(self, path):
        return path if path.startswith('http') else self.host + path

    def get_bytes(self, path):
        """Return a file's bytes (the 3CP .xlsx), or None. Same retries and politeness as get()."""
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
        """Return the page HTML, or None if it could not be fetched (errors are logged, not raised)."""
        if self.fixtures is not None:
            key = path.replace(self.host, '')
            return self.fixtures.get(key) or self.fixtures.get(key.rstrip('/'))
        url = self.url(path)
        self.last_404 = False
        for attempt, wait in enumerate([0, 8, 20]):
            if wait:
                time.sleep(wait)
            try:
                req = urllib.request.Request(url, headers={'User-Agent': UA, 'Accept': 'text/html'})
                with urllib.request.urlopen(req, timeout=25) as r:
                    data = r.read()
                    if r.headers.get('Content-Encoding') == 'gzip':
                        data = gzip.decompress(data)
                    self.n_fetch += 1
                    time.sleep(self.delay)
                    return data.decode('utf-8', 'replace')
            except urllib.error.HTTPError as e:
                self.log(f'  HTTP {e.code} {url} (attempt {attempt + 1})')
                if e.code == 404:
                    self.last_404 = True
                    break
                self.last_404 = False
            except Exception as e:  # noqa
                self.log(f'  {type(e).__name__}: {e} {url} (attempt {attempt + 1})')
        self.n_err += 1
        self.errors.append(url)
        return None


# ---------------------------------------------------------------- page parsers
def district_links(index_html):
    """[(slug, path)] for every district on the results index."""
    out = {}
    for m in re.finditer(r'href="([^"]*?/results-by-district/([A-Za-z0-9-]+?)-district-results)/?"', index_html, re.I):
        out.setdefault(m.group(2).lower(), m.group(1))   # 2026 links are capitalised (Albert-Park-District-results)
    return sorted(out.items())


def parse_summary(p):
    t = p.text
    g = lambda pat: (re.search(pat, t, re.I) or [None, None])[1]
    elected = None
    m = re.search(r'(?:Elected member|Successful candidate)\s*\n?\s*(.+?)\s*\n', t)
    if m and not re.match(r'(recheck|election night|first pref|preliminary|total|the successful candidate|votes counted)', m.group(1), re.I):
        elected = m.group(1).strip()
    return {
        'enrolment': num(g(r'(?:close of rolls?|Total enrolled voters):\s*([\d,]+)')),
        'formal': num(g(r'Formal votes:\s*([\d,]+)')),
        'informal': num(g(r'Informal votes:\s*([\d,]+)')),
        'total_votes': num(g(r'Total votes:\s*([\d,]+)')),
        'elected': elected,
        'stage': next((h for h in p.headings if re.search(r'first preference', h, re.I)), None),
    }


def parse_candidate_table(tables):
    """The district page's first-preference table: Candidate | Party | 1st pref. votes | % votes."""
    for t in tables:
        if t and len(t[0]) >= 3 and t[0][0].lower().startswith('candidate') and 'pref' in t[0][2].lower():
            return [{'name': r[0], 'party_name': r[1], 'votes': num(r[2]), 'pct': r[3] if len(r) > 3 else ''} for r in t[1:] if len(r) >= 3 and r[0]]
    return []


def parse_final_table(tables):
    """'Results after distribution of preferences' table: Candidate | Party | Votes after distribution | % votes."""
    for t in tables:
        if t and len(t[0]) >= 3 and t[0][0].lower().startswith('candidate') and 'distribution' in t[0][2].lower():
            return [{'name': r[0], 'party_name': r[1], 'votes': num(r[2]), 'pct': r[3] if len(r) > 3 else ''} for r in t[1:] if len(r) >= 3 and r[0]]
    return []


def parse_tcp_table(tables):
    """District-page 'Two candidate preferred vote' table: Candidate | Party | Preferred votes | %. (The two-party table has Party first.)"""
    for t in tables:
        if t and len(t[0]) >= 3 and t[0][0].lower().startswith('candidate') and 'preferred' in t[0][2].lower():
            return [{'name': r[0], 'party_name': r[1], 'votes': num(r[2]), 'pct': r[3] if len(r) > 3 else ''} for r in t[1:] if len(r) >= 3 and r[0]]
        # 2026 layout: Party | Candidate | Preferred votes | % preferred votes
        if t and len(t[0]) >= 3 and t[0][0].lower().startswith('party') and t[0][1].lower().startswith('candidate') and 'preferred' in t[0][2].lower():
            return [{'name': r[1], 'party_name': r[0], 'votes': num(r[2]), 'pct': r[3] if len(r) > 3 else ''} for r in t[1:] if len(r) >= 3 and r[1]]
    return []


def parse_tpp_table(tables):
    for t in tables:
        if t and len(t[0]) >= 3 and t[0][0].lower().startswith('party') and not t[0][1].lower().startswith('candidate') and 'preferred' in t[0][2].lower():
            return [{'party_name': r[0], 'name': r[1], 'votes': num(r[2]), 'pct': r[3] if len(r) > 3 else ''} for r in t[1:] if len(r) >= 3 and r[0]]
    return []


def parse_booth_table(rows):
    """rows[0] = ['', cand1, ..., '', ''] ; rows[1] = ['Voting Centres', party1, ..., 'Informal votes', 'Total votes polled']"""
    if len(rows) < 2:
        return [], []
    names = rows[0][1:]
    hdr2 = [h.lower() for h in rows[1]]
    cand_cols = [(i + 1, n) for i, n in enumerate(names) if n]
    inf_col = next((i for i, h in enumerate(hdr2) if 'informal' in h), None)
    tot_col = next((i for i, h in enumerate(hdr2) if 'total' in h), None)
    out = []
    for r in rows[2:]:
        if not r or not r[0] or r[0].lower() in SKIP_ROWS:
            continue
        if len(r) < len(rows[1]):
            continue
        label = r[0].strip()
        kind = VOTE_TYPE_ROWS.get(label.lower(), 'ordinary')
        out.append({'label': label, 'kind': kind, 'votes': {n: num(r[i]) for i, n in cand_cols},
                    'informal': num(r[inf_col]) if inf_col is not None else None,
                    'total': num(r[tot_col]) if tot_col is not None else None})
    return out, [n for _, n in cand_cols]


SECTION_KIND = {'ordinary votes': 'ordinary', 'early voting centres': 'early', 'declaration votes': None}
DECL_KIND = {'absent votes': 'absent', 'marked as voted votes': 'marked_as_voted', 'postal votes': 'postal', 'provisional votes': 'provisional',
             'other early votes': 'early', 'early votes': 'early', 'hospital votes': 'hospital', 'early declaration votes': 'early_declaration'}


def parse_booth_table_2026(rows, names):
    """2026 layout: one header row ['', 'SURNAME, Given [party]', ..., ('Miss-sorts'), 'Informal votes', 'Total votes polled'],
    then 'Total ...' and 'Percentage ...' rows, then sections: 'Ordinary votes' (booths) / 'Early voting centres' (EVCs, 'Other early votes') /
    'Declaration votes' (absent, marked as voted, postal, provisional), each closed by a '... total' row."""
    hdr = rows[0]
    def match(h):
        h = (h or '').strip()
        for n in sorted(names, key=len, reverse=True):
            if h == n or h.startswith(n + ' ') or _norm(h).startswith(_norm(n)):
                return n
        return None
    cand_cols = [(i, match(h)) for i, h in enumerate(hdr) if i and match(h)]
    inf_col = next((i for i, h in enumerate(hdr) if 'informal' in h.lower()), None)
    tot_col = next((i for i, h in enumerate(hdr) if 'total' in h.lower()), None)
    out, section = [], None
    for r in rows[1:]:
        if not r or not r[0]:
            continue
        label = r[0].strip(); low = label.lower()
        if low in SECTION_KIND:
            section = SECTION_KIND[low]; continue
        if low.startswith('total') or low.startswith('percentage') or low.endswith(' total'):
            continue
        kind = DECL_KIND.get(low) or section or 'ordinary'
        out.append({'label': label, 'kind': kind, 'votes': {n: num(r[i]) for i, n in cand_cols if i < len(r)},
                    'informal': num(r[inf_col]) if inf_col is not None and inf_col < len(r) else None,
                    'total': num(r[tot_col]) if tot_col is not None and tot_col < len(r) else None})
    return out


def booth_rows(tables, names):
    """Booth rows from a by-voting-centre page, in either the 2026 or the 2022 layout."""
    for t in tables:
        if t and len(t) > 2 and any(r and r[0].strip().lower() in ('ordinary votes', 'total first preference votes', 'total two candidate preferred votes') for r in t[:5]):
            return parse_booth_table_2026(t, names)
    t = next((t for t in tables if t and len(t) > 2 and t[1] and t[1][0].lower().startswith('voting')), [])
    return parse_booth_table(t)[0]


def parse_distribution(rows, names=()):
    """names: the district's candidate names ('SURNAME, Given'); 2026 header cells add the party after the name, so each header is
    matched to the longest name it starts with."""
    if len(rows) < 2:
        return []
    def who(h):
        h = (h or '').strip()
        best = max((n for n in names if h == n or h.startswith(n + ' ')), key=len, default=None)
        return best or h
    cands = [who(c) for c in rows[0][1:] if c and c.upper() != 'TOTAL']
    out, count_no, excluded = [], 0, set()
    for i, c in enumerate(cands):
        out.append({'count_no': 0, 'candidate': c, 'transfer': 0, 'progressive_total': num(rows[1][i + 1]) if i + 1 < len(rows[1]) else None, 'excluded': 0})
    i = 2
    while i < len(rows):
        r = rows[i]
        m = re.match(r'Transfer of ([\d,]+) ballot papers of (.+?) \((\d+)(?:st|nd|rd|th) excluded candidate\)', r[0]) if r else None
        m2 = re.match(r'([\d,]+) ballot papers transferred from (\d+)(?:st|nd|rd|th) excluded candidate,\s*(.+)$', r[0].strip()) if r and r[0] else None
        if m or m2:
            count_no += 1
            excl = who((m.group(2) if m else m2.group(3)).strip())
            m = m or m2
            prog = rows[i + 1] if i + 1 < len(rows) and rows[i + 1] and rows[i + 1][0].lower().startswith(('progressive', 'final')) else None
            for j, c in enumerate(cands):
                if c in excluded:
                    continue
                t = num(r[j + 1]) if j + 1 < len(r) else None
                pt = num(prog[j + 1]) if prog and j + 1 < len(prog) else None
                if c == excl:
                    t, pt = -num(m.group(1)), 0
                out.append({'count_no': count_no, 'candidate': c, 'transfer': t or 0, 'progressive_total': pt, 'excluded': int(c == excl)})
            excluded.add(excl)
            i += 2 if prog else 1
        else:
            i += 1
    return out


# ---------------------------------------------------------------- the 3CP spreadsheet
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
    sheets = sorted(n for n in z.namelist() if re.match(r'xl/worksheets/sheet\d+\.xml$', n))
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
    printed = next((re.sub(r'^Print Date/Time:\s*', '', str(r[0])) for r in rows if r and isinstance(r[0], str) and r[0].startswith('Print Date')), None)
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
def scrape_district(f, dslug, path, election_id, log=print, prev_c=None):
    cid = f'vic-{dslug}'
    doc = f.get(path)
    if doc is None:
        return None
    mlu = re.search(r'Last updated:\s*([A-Za-z]+,\s*\d{1,2}\s+[A-Za-z]+\s+\d{4}\s+\d{1,2}:\d{2}:\d{2})', re.sub(r'<[^>]+>', ' ', doc))
    lu = re.sub(r'\s+', ' ', mlu.group(1)) if mlu else None   # the VEC re-stamps every page every 5 minutes, so this is a record only
    p = parse_html(doc)
    title = next((h for h in p.headings if 'district' in h.lower()), dslug)
    dname = re.sub(r'\s+District.*$', '', title, flags=re.I).strip() or dslug.replace('-', ' ').title()
    summary = parse_summary(p)
    cands = parse_candidate_table(p.tables)
    cand_ids, out_c = {}, []
    for pos, c in enumerate(cands, start=1):
        cand_id = f'{cid}-{pos}'
        cand_ids[c['name']] = cand_id
        sur, _, given = c['name'].partition(',')
        out_c.append({'candidate_id': cand_id, 'name': c['name'], 'surname': sur.strip().title(), 'given_name': given.strip(),
                      'party_name': c['party_name'], 'party': canon_from_name(c['party_name']), 'ballot_position': pos,
                      'fp_votes': c['votes'], 'pct': c['pct'],
                      'elected': int(bool(summary['elected']) and _norm(summary['elected']).startswith(_norm(c['name'])))})
    final = [{'candidate_id': cand_ids.get(r['name'], r['name']), 'votes': r['votes'], 'pct': r['pct']} for r in parse_final_table(p.tables)]
    tcp_total = [{'candidate_id': cand_ids.get(r['name'], r['name']), 'votes': r['votes'], 'pct': r['pct']} for r in parse_tcp_table(p.tables)]
    tpp = [{'candidate_id': cand_ids.get(r['name'], r['name']), 'party': canon_from_name(r['party_name']), 'votes': r['votes'], 'pct': r['pct']} for r in parse_tpp_table(p.tables)]
    # skip the by-voting-centre pages when the district totals on this page (votes counted, every candidate's first preferences,
    # the two-candidate and final counts) are exactly as they were at our last complete read; re-read in full at least every REFRESH_SECONDS
    m3 = re.search(r'href="([^"]+?\.xlsx)"[^>]*>\s*3CP results by voting centre', doc, flags=re.I)
    tcp3_href = html.unescape(m3.group(1)) if m3 else None
    page_sig = digest({'s': [summary.get(k) for k in ('formal', 'informal', 'total_votes', 'elected')], 'c': [c['votes'] for c in cands],
                       't': [r['votes'] for r in tcp_total], 'f': [r['votes'] for r in final], **({'x3': tcp3_href} if tcp3_href else {})})
    def _prev_sig(pc):   # the same signature rebuilt from a stored contest (for feeds written before page_sig existed)
        return pc.get('page_sig') or digest({'s': [pc.get(k) for k in ('formal', 'informal', 'total_votes', 'elected')], 'c': [x.get('fp_votes') for x in pc.get('candidates', [])],
                                             't': [r.get('votes') for r in pc.get('tcp_total', [])], 'f': [r.get('votes') for r in pc.get('final_pair', [])],
                                             **({'x3': (pc.get('tcp3') or {}).get('href')} if (pc.get('tcp3') or {}).get('href') else {})})
    if prev_c and prev_c.get('vec_updated') and _prev_sig(prev_c) == page_sig and time.time() - (prev_c.get('full_at') or 0) < REFRESH_SECONDS:
        c = json.loads(json.dumps(prev_c)); c['_skipped'] = True
        return c
    links = {k: v for k, v in p.links}
    hrefs = [v for _, v in p.links]
    def sub(suffix, link_id):
        if link_id in links:
            return links[link_id]
        return next((h for h in hrefs if h.rstrip('/').endswith(suffix) and dslug in h), None)
    fp_path = sub('district-results-by-voting-centre', 'FPVResultsLink')
    tcp_path = sub('2cp-results-by-voting-centre', 'TwoCPLink')
    dist_path = sub('results-distribution', 'DistributionsLink')
    booths = {}
    def booth(label, kind):
        evc = kind == 'early' and label.lower() not in ('early votes',)
        bid = f'{cid}-{slug(label)}' if kind == 'ordinary' else (f'{cid}-early-{slug(label)}' if evc else f'{cid}-{kind}')
        if bid not in booths:
            booths[bid] = {'booth_id': bid, 'name': label if (kind == 'ordinary' or evc) else f'{dname} {kind.replace("_", " ")}',
                           'type': kind, 'fp': {}, 'informal': None, 'total': None, 'tcp': {}, 'reported': False}
        return booths[bid]
    complete = True
    prev_b = (prev_c or {}).get('booths', {})
    if fp_path:
        d2 = f.get(fp_path)
        complete &= d2 is not None or f.last_404
        if d2 is None and prev_b and not f.last_404:   # rate-limited or down: keep the booths from the last good read, don't blank them
            booths.update(json.loads(json.dumps(prev_b)))
        if d2:
            rows = booth_rows(parse_html(d2).tables, list(cand_ids))
            for r in rows:
                b = booth(r['label'], r['kind'])
                b['fp'] = {cand_ids[n]: v for n, v in r['votes'].items() if n in cand_ids and v is not None} if r['total'] else {}
                b['informal'], b['total'] = r['informal'], r['total']
                b['reported'] = bool(r['total'])
    if tcp_path:
        d3 = f.get(tcp_path)
        complete &= d3 is not None or f.last_404
        if d3 is None and not f.last_404:
            for bid, ob in prev_b.items():
                if ob.get('tcp') and bid in booths:
                    booths[bid]['tcp'] = dict(ob['tcp'])
        if d3:
            rows = booth_rows(parse_html(d3).tables, list(cand_ids))
            for r in rows:
                b = booth(r['label'], r['kind'])
                b['tcp'] = {cand_ids[n]: v for n, v in r['votes'].items() if n in cand_ids and v is not None} if r['total'] else {}
                if not b['reported'] and r['total']:
                    b['reported'] = True
    dop = []
    if dist_path:
        d4 = f.get(dist_path)
        if d4:
            t = next((t for t in parse_html(d4).tables if t and len(t) > 1 and t[1] and t[1][0].lower().startswith(('total first preference', 'first preference'))), [])
            dop = [{**r, 'candidate_id': cand_ids.get(r.pop('candidate'), None)} for r in parse_distribution(t, list(cand_ids))]
    tcp3 = None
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
    # the two-candidate-preferred pair: from the final table if published, else the 2CP table's two candidates
    tcp_pair = [x['candidate_id'] for x in final] if len(final) == 2 else (sorted({k for b in booths.values() for k in b['tcp']}) or [x['candidate_id'] for x in tcp_total])
    # totals by vote type (ordinary = sum of election-day booths), handy for the % counted indicator
    return {'contest_id': cid, 'name': dname, 'election_id': election_id, **summary,
            'candidates': out_c, 'final_pair': final, 'tcp_total': tcp_total, 'tpp': tpp, 'tcp_pair': tcp_pair, 'booths': booths, 'dop': dop,
            'pages': {'district': path, 'fp': fp_path, 'tcp': tcp_path, 'dist': dist_path, **({'tcp3': tcp3_href} if tcp3_href else {})}, 'vec_updated': lu if complete else None, 'page_sig': page_sig, 'full_at': int(time.time()),
            **({'tcp3': tcp3} if tcp3 else {})}


def _norm(x):
    return re.sub(r'[^a-z]', '', str(x or '').lower())


# ---------------------------------------------------------------- change stamping
def digest(obj):
    return hashlib.sha1(json.dumps(obj, sort_keys=True, separators=(',', ':')).encode()).hexdigest()[:12]


LOG_KEEP = 500   # entries in the published changes.json (the dashboard shows the latest 30 seat updates)
ARCHIVE_COLS = ['at', 'date_melbourne', 'contest_id', 'booth_id', 'booth_type', 'what', 'candidate_id', 'party', 'surname', 'fp_change', 'tcp_change']
ARCHIVE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'archive')


def archive_rows(changes, feed):
    """The change log as CSV rows by Melbourne day: one row per candidate whose votes moved (first preferences and/or two-candidate),
    one row with the candidate columns empty for a change with no vote figures (district totals, older log lines)."""
    try:
        from zoneinfo import ZoneInfo
        tz = ZoneInfo('Australia/Melbourne')
    except Exception:
        tz = datetime.timezone(datetime.timedelta(hours=11))
    by_day = {}
    for ch in changes:
        c = feed.get('contests', {}).get(ch['contest_id'], {})
        cands = {k['candidate_id']: k for k in c.get('candidates', [])}
        b = (c.get('booths') or {}).get(ch.get('booth_id') or '', {})
        try:
            day = datetime.datetime.fromisoformat(ch['at']).astimezone(tz).date().isoformat()
        except Exception:
            day = ch['at'][:10]
        base = [ch['at'], day, ch['contest_id'], ch.get('booth_id') or '', b.get('type', ''), ch.get('what', '')]
        fp, tcp = ch.get('fp') or {}, ch.get('tcp') or {}
        ids = sorted(set(fp) | set(tcp))
        rows = [base + [i, cands.get(i, {}).get('party', ''), cands.get(i, {}).get('surname', ''), fp.get(i, ''), tcp.get(i, '')] for i in ids] or [base + ['', '', '', '', '']]
        by_day.setdefault(day, []).extend(rows)
    return by_day


def archive_changes(changes, feed, folder=ARCHIVE_DIR):
    """Append this cycle's changes to live/archive/changes_YYYY-MM-DD.csv: the whole count's history, kept beside the poller and not
    published (the site's changes.json keeps only the latest entries)."""
    import csv
    os.makedirs(folder, exist_ok=True)
    for day, rows in archive_rows(changes, feed).items():
        path = os.path.join(folder, f'changes_{day}.csv')
        fresh = not os.path.exists(path)
        with open(path, 'a', newline='') as fh:
            w = csv.writer(fh)
            if fresh:
                w.writerow(ARCHIVE_COLS)
            w.writerows(rows)


def stamp(new, prev, now):
    """Carry `first_seen`/`updated_at` forward where nothing changed; stamp `now` where it did. Returns the change log entries."""
    changes = []
    pc = (prev or {}).get('contests', {})
    for cid, c in new['contests'].items():
        old = pc.get(cid)
        sig = digest({k: c.get(k) for k in ('enrolment', 'formal', 'informal', 'total_votes', 'elected', 'candidates', 'final_pair', 'tcp_total', 'dop', 'tcp3')})
        c['sig'] = sig
        if old and old.get('sig') == sig:
            c['updated_at'], c['first_seen'] = old.get('updated_at'), old.get('first_seen')
        else:
            c['updated_at'] = now
            c['first_seen'] = (old or {}).get('first_seen') or now
            changes.append({'at': now, 'contest_id': cid, 'booth_id': None, 'what': 'district totals' + (' + final count' if c['final_pair'] else '')})
        ob = (old or {}).get('booths', {})
        for bid, b in c['booths'].items():
            bs = digest({'fp': b['fp'], 'tcp': b['tcp'], 'informal': b['informal'], 'total': b['total'], **({'tcp3': b['tcp3']} if b.get('tcp3') else {})})
            b['sig'] = bs
            o = ob.get(bid)
            if o and o.get('sig') == bs:
                b['updated_at'], b['first_seen'] = o.get('updated_at'), o.get('first_seen')
            else:
                b['updated_at'] = now
                b['first_seen'] = (o or {}).get('first_seen') or now
                if b['reported']:
                    ch = {'at': now, 'contest_id': cid, 'booth_id': bid, 'what': 'first figures' if not (o or {}).get('reported') else 'revised'}
                    # what came in: the change in each candidate's first preferences and two-candidate votes at this booth (shown on the dashboard's Latest counts)
                    for key in ('fp', 'tcp'):
                        nv, ov = b.get(key) or {}, ((o or {}).get(key) or {}) if (o or {}).get('reported') else {}
                        d = {k: (nv.get(k) or 0) - (ov.get(k) or 0) for k in set(nv) | set(ov)}
                        d = {k: v for k, v in d.items() if v}
                        if d: ch[key] = d
                    changes.append(ch)
    return changes


def counted_summary(c):
    """Votes counted so far by vote type, and the share of 2022-style enrolment that represents."""
    by = {}
    for b in c['booths'].values():
        if b['reported']:
            by[b['type']] = by.get(b['type'], 0) + (b['total'] or 0)
    n_rep = sum(1 for b in c['booths'].values() if b['type'] == 'ordinary' and b['reported'])
    n_all = sum(1 for b in c['booths'].values() if b['type'] == 'ordinary')
    return {'by_type': by, 'booths_reported': n_rep, 'booths_listed': n_all,
            'pct_enrolment': round(100.0 * (c['total_votes'] or sum(by.values())) / c['enrolment'], 1) if c.get('enrolment') else None}


# ---------------------------------------------------------------- upper house (Legislative Council regions)
def region_links(index_html):
    """[(slug, path)] for every region on the upper-house results index (slug like 'northern-victoria')."""
    out = {}
    for m in re.finditer(r'href="([^"]*?/region-summary-page/([A-Za-z0-9-]+?)-region-results)/?"', index_html, re.I):
        out.setdefault(m.group(2).lower(), m.group(1))
    return sorted(out.items())


def parse_group_table(tables):
    """Region page first preferences: (letter) | Group Name | Above the line | Below the line | Total votes counted | % | Indicative quota.
    Ungrouped candidates have a blank letter and their own name in the Group Name column."""
    for t in tables:
        if not t or len(t[0]) < 5:
            continue
        hdr = [h.lower() for h in t[0]]
        if not any('group name' in h for h in hdr) or not any('above the line' in h for h in hdr):
            continue
        col = lambda k: next((i for i, h in enumerate(hdr) if k in h), None)
        iname, ia, ib, it, ip, iq = col('group name'), col('above the line'), col('below the line'), col('total'), col('%'), col('quota')
        g = lambda r, i: r[i] if i is not None and i < len(r) else ''
        out = []
        for r in t[1:]:
            if len(r) <= iname or not r[iname].strip():
                continue
            out.append({'letter': r[0].strip() if iname > 0 else '', 'name': r[iname].strip(), 'atl': num(g(r, ia)), 'btl': num(g(r, ib)),
                        'votes': num(g(r, it)), 'pct': g(r, ip), 'quota': g(r, iq)})
        return out
    return []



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


def lc_keep_split(rid, groups, template):
    """ATL/BTL for a declared region's groups (the declared page doesn't split them): from the template, else the newest
    snapshot that has them, where the group's total is unchanged"""
    def find(src):
        return {(g.get('letter') or g['name']): g for g in (src or {}).get('groups', []) if g.get('atl') is not None}
    pool = find(template)
    if not pool and LC_OUT_DIR:
        for snap in sorted(glob.glob(os.path.join(LC_OUT_DIR, 'snapshots', 'lc_*.json.gz')), reverse=True):
            try:
                pool = find(json.load(gzip.open(snap, 'rt')).get('regions', {}).get(rid))
            except Exception:
                continue
            if pool:
                break
    for g in groups:
        t = pool.get(g.get('letter') or g['name'])
        if t and t.get('votes') == g.get('votes'):
            g['atl'], g['btl'] = t['atl'], t['btl']
    return groups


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


def scrape_region(f, rslug, path, election_id, log=print, prev_r=None):
    rid = f'vicr-{rslug}'
    doc = f.get(path)
    if doc is None:
        return None
    mlu = re.search(r'Last updated:\s*([A-Za-z]+,\s*\d{1,2}\s+[A-Za-z]+\s+\d{4}\s+\d{1,2}:\d{2}:\d{2})', re.sub(r'<[^>]+>', ' ', doc))
    lu = re.sub(r'\s+', ' ', mlu.group(1)) if mlu else None
    p = parse_html(doc)
    title = next((h for h in p.headings if 'region' in h.lower()), rslug)
    rname = re.sub(r'\s+Region.*$', '', title, flags=re.I).strip() or rslug.replace('-', ' ').title()
    summary = parse_summary(p)
    if summary.get('elected') and re.search(r'will display|has been declared|votes counted', summary['elected'], re.I):
        summary['elected'] = None   # 'The elected candidates will display when ... has been declared'
    groups = parse_group_table(p.tables)
    members = parse_elected_members(doc, p.text)
    declared = len(members) >= 5
    template = None
    if declared:
        summary['elected'] = '; '.join(m['name'] for m in members)
        if not groups:
            template = lc_template(rid, prev_r)
            groups = lc_groups_from_candidates(rid, parse_candidate_fp_table(p.tables), template, summary.get('formal'))
            groups = lc_keep_split(rid, groups, template)
    gids, out_g = {}, []
    for pos, g in enumerate(groups, start=1):
        gid = f'{rid}-{g["letter"].lower()}' if g['letter'] else f'{rid}-u-{slug(g["name"])}'
        gids[g['name']] = gid
        out_g.append({'group_id': gid, 'letter': g['letter'], 'name': g['name'], 'party': canon_from_name(g['name']), 'ballot_position': pos,
                      'atl': g['atl'], 'btl': g['btl'], 'votes': g['votes'], 'pct': g['pct'], 'quota': g['quota']})
    page_sig = digest({'s': [summary.get(k) for k in ('formal', 'informal', 'total_votes', 'elected')], 'g': [(g['atl'], g['btl'], g['votes']) for g in groups], 'm': members})
    if prev_r and prev_r.get('vec_updated') and prev_r.get('page_sig') == page_sig and time.time() - (prev_r.get('full_at') or 0) < REFRESH_SECONDS:
        r = json.loads(json.dumps(prev_r)); r['_skipped'] = True
        return r
    vc_path = next((h for _, h in p.links if h.rstrip('/').lower().endswith('results-by-voting-centre') and rslug in h.lower()), None)
    booths, complete = {}, True
    if vc_path:
        d2 = f.get(vc_path)
        complete &= d2 is not None or f.last_404
        if d2 is None and prev_r and not f.last_404:
            booths.update(json.loads(json.dumps(prev_r.get('booths', {}))))
        if d2:
            for r in booth_rows(parse_html(d2).tables, list(gids)):
                label, kind = r['label'], r['kind']
                evc = kind == 'early' and label.lower() not in ('early votes',)
                bid = f'{rid}-{slug(label)}' if kind == 'ordinary' else (f'{rid}-early-{slug(label)}' if evc else f'{rid}-{kind}')
                booths[bid] = {'booth_id': bid, 'name': label if (kind == 'ordinary' or evc) else f'{rname} {kind.replace("_", " ")}', 'type': kind,
                               'fp': {gids[n]: v for n, v in r['votes'].items() if n in gids and v is not None} if r['total'] else {},
                               'informal': r['informal'], 'total': r['total'], 'reported': bool(r['total'])}
    out = {'region_id': rid, 'name': rname, 'election_id': election_id, **summary, 'groups': out_g, 'booths': booths,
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
    return out


def stamp_lc(new, prev, now):
    """first_seen/updated_at for regions and their booths, as stamp() does for districts. Returns the number of booths changed."""
    n = 0
    pr = (prev or {}).get('regions', {})
    for rid, r in new['regions'].items():
        old = pr.get(rid) or {}
        sig = digest({k: r.get(k) for k in ('enrolment', 'formal', 'informal', 'total_votes', 'elected', 'groups')})
        r['sig'] = sig
        if old.get('sig') == sig:
            r['updated_at'], r['first_seen'] = old.get('updated_at'), old.get('first_seen')
        else:
            r['updated_at'], r['first_seen'] = now, old.get('first_seen') or now
        ob = old.get('booths', {})
        for bid, b in r['booths'].items():
            b['sig'] = digest({'fp': b['fp'], 'informal': b['informal'], 'total': b['total']})
            o = ob.get(bid) or {}
            if o.get('sig') == b['sig']:
                b['updated_at'], b['first_seen'] = o.get('updated_at'), o.get('first_seen')
            else:
                b['updated_at'], b['first_seen'] = now, o.get('first_seen') or now
                n += bool(b['reported'])
    return n


def lc_sweep(f, args, log=print):
    """Read the upper-house region pages and write lc_latest.json (+ a snapshot). Returns True if anything changed."""
    lc_base = args.lc_base or args.base.replace('district-election-page', 'region-election-page')
    if lc_base == args.base:
        return False
    index = f.get(lc_base if not args.fixtures else lc_base.replace(f.host, ''))
    if index is None:
        log('  upper house: could not fetch the region index')
        return False
    links = region_links(index)
    global LC_OUT_DIR
    LC_OUT_DIR = args.out
    path = os.path.join(args.out, 'lc_latest.json')
    prev = None
    if os.path.exists(path):
        try:
            prev = json.load(open(path))
        except Exception:
            prev = None
    regions, n_skip = {}, 0
    for rslug, rpath in links:
        pr = (prev or {}).get('regions', {}).get(f'vicr-{rslug}')
        r = scrape_region(f, rslug, rpath, args.election_id, log, prev_r=pr)
        if r is None:
            if pr:
                regions[pr['region_id']] = pr
            log(f'  upper house {rslug}: not fetched' + (' (keeping previous)' if pr else ''))
            continue
        n_skip += r.pop('_skipped', False)
        r['counted'] = counted_summary(r)
        regions[r['region_id']] = r
    if not regions:
        return False
    tnow = datetime.datetime.now().astimezone().isoformat(timespec='seconds')
    new = {'election_id': args.election_id, 'base': lc_base, 'fetched_at': tnow, 'regions': regions}
    nb = stamp_lc(new, prev, tnow)
    changed = nb > 0 or any(r['updated_at'] == tnow for r in regions.values()) or prev is None
    new['n_changed_booths'] = nb
    tmp = path + '.tmp'
    with open(tmp, 'w') as fh:
        json.dump(new, fh, separators=(',', ':'))
    os.replace(tmp, path)
    if changed and not args.no_snapshots:
        os.makedirs(os.path.join(args.out, 'snapshots'), exist_ok=True)
        with gzip.open(os.path.join(args.out, 'snapshots', 'lc_' + tnow.replace(':', '').replace('+', 'p') + '.json.gz'), 'wt') as fh:
            json.dump(new, fh, separators=(',', ':'))
    log(f'  upper house: {len(regions)} regions ({n_skip} unchanged), {nb} voting centres changed, '
        + ', '.join(f'{r["name"]} {r["counted"]["pct_enrolment"]}%' for r in regions.values()))
    return changed


# ---------------------------------------------------------------- one cycle
def run_cycle(args, log=print):
    t0 = time.time()
    now = datetime.datetime.now().astimezone().isoformat(timespec='seconds')
    f = Fetcher(args.base, delay=args.delay, fixtures=args.fixtures, log=log)
    index = f.get(args.base if not args.fixtures else args.base.replace(f.host, ''))
    if index is None:
        log('could not fetch the results index; nothing written')
        return None
    links = district_links(index)
    if args.districts:
        want = set(args.districts.split(','))
        links = [(s, p) for s, p in links if s in want]
    log(f'{len(links)} districts listed at {args.base}')
    prev = None
    latest_path = os.path.join(args.out, 'latest.json')
    if os.path.exists(latest_path):
        try:
            prev = json.load(open(latest_path))
        except Exception:
            prev = None
    contests = {}; n_skip = 0
    import subprocess
    root = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
    st = {'prev_pub': prev, 'last_pub': time.time(), 'n_pub': 0}

    def git_publish(stamp_t):
        cmd = args.publish_cmd or ('git add site/data/live/latest.json site/data/live/status.json site/data/live/changes.json && '
                                   '{ [ ! -f site/data/live/lc_latest.json ] || git add site/data/live/lc_latest.json; } && '
                                   f'(git diff --cached --quiet || (git commit -q -m "live feed {stamp_t}" && git push -q))')
        try:
            r = subprocess.run(cmd, shell=True, cwd=root, capture_output=True, text=True, timeout=180)
            return r.returncode == 0, (r.stderr or r.stdout).strip()[-300:]
        except Exception as e:  # noqa
            return False, str(e)

    def emit(final):
        """Write latest.json (and publish) from what this sweep has read so far, on top of the last published state.
        Mid-sweep emits only happen when something changed; times are the moment each change was first published."""
        tnow = datetime.datetime.now().astimezone().isoformat(timespec='seconds')
        pp = st['prev_pub']
        merged = contests if final else {**(pp or {}).get('contests', {}), **contests}
        new = {'election_id': args.election_id, 'base': args.base, 'fetched_at': tnow, 'contests': dict(merged)}
        changes = stamp(new, pp, tnow)
        new['n_changed_booths'] = sum(1 for ch in changes if ch['booth_id'])
        new['n_changed_contests'] = len({ch['contest_id'] for ch in changes})
        if not final and not changes:
            return new, changes
        tmp = latest_path + '.tmp'
        with open(tmp, 'w') as fh:
            json.dump(new, fh, separators=(',', ':'))
        os.replace(tmp, latest_path)
        log_path = os.path.join(args.out, 'changes.json')
        old_log = []
        if os.path.exists(log_path):
            try:
                old_log = json.load(open(log_path))
            except Exception:
                old_log = []
        json.dump((changes + old_log)[:LOG_KEEP], open(log_path, 'w'), separators=(',', ':'))   # the site reads this every feed: kept short
        if changes:
            try:
                archive_changes(changes, new)   # the full history, as CSV, not published
            except Exception as e:
                log(f'archive failed: {e}')
        status = {'fetched_at': tnow, 'seconds': round(time.time() - t0, 1), 'fetches': f.n_fetch, 'errors': f.errors,
                  'districts': len(new['contests']), 'changed_booths': new['n_changed_booths'], 'changed_contests': new['n_changed_contests'],
                  'interval': args.loop, 'partial': not final}
        json.dump(status, open(os.path.join(args.out, 'status.json'), 'w'), indent=1)
        st['prev_pub'] = new
        # a refit of the preference flows (tools/calib_loop.py rewrites site/data/calib_2026.json) rides along with the next full sweep
        try:
            cal_m = os.path.getmtime(os.path.join(args.out, '..', 'calib_2026.json'))
        except OSError:
            cal_m = None
        cal_changed = cal_m is not None and cal_m != st.get('calib_mtime')
        if (args.publish or args.publish_cmd) and (changes or (final and (st.get('lc_changed') or cal_changed))):
            ok, msg = git_publish(tnow)
            st['n_pub'] += ok; st['last_pub'] = time.time()
            if ok: st['calib_mtime'] = cal_m
            log(('published' if ok else f'publish failed: {msg}') + ('' if final else f' (mid-sweep: {new["n_changed_booths"]} booths in {new["n_changed_contests"]} districts)'))
        return new, changes

    fails = 0; broke = False
    for i, (dslug, path) in enumerate(links, start=1):
        if fails >= 3:
            if not broke:
                log(f'  the VEC is not responding (3 districts in a row); ending this sweep early and keeping the last figures for the rest')
                broke = True
            if prev and f'vic-{dslug}' in prev.get('contests', {}):
                contests[f'vic-{dslug}'] = prev['contests'][f'vic-{dslug}']
            continue
        d = scrape_district(f, dslug, path, args.election_id, log, prev_c=(prev or {}).get('contests', {}).get(f'vic-{dslug}'))
        fails = fails + 1 if d is None else 0
        if d is None:
            log(f'  [{i}/{len(links)}] {dslug}: not fetched' + (' (keeping previous)' if prev and f'vic-{dslug}' in prev.get('contests', {}) else ''))
            if prev and f'vic-{dslug}' in prev.get('contests', {}):
                contests[f'vic-{dslug}'] = prev['contests'][f'vic-{dslug}']
            continue
        skipped = d.pop('_skipped', False); n_skip += skipped
        d['counted'] = counted_summary(d)
        contests[d['contest_id']] = d
        if skipped:
            continue
        nb = sum(1 for b in d['booths'].values() if b['reported'] and b['type'] == 'ordinary')
        log(f'  [{i}/{len(links)}] {d["name"]}: {len(d["candidates"])} candidates, {nb} booths reported, {d["counted"]["pct_enrolment"]}% of enrolment counted')
        if (args.publish or args.publish_cmd) and args.publish_every and time.time() - st['last_pub'] >= args.publish_every and i < len(links):
            emit(final=False)
    if not args.no_lc and not broke:
        try:
            st['lc_changed'] = lc_sweep(f, args, log)
        except Exception as e:  # never let the upper house stop the lower-house feed
            import traceback; traceback.print_exc()
            log(f'  upper house sweep failed: {e}')
    new, changes = emit(final=True)
    os.makedirs(os.path.join(args.out, 'snapshots'), exist_ok=True)
    if not args.no_snapshots:
        with gzip.open(os.path.join(args.out, 'snapshots', new['fetched_at'].replace(':', '').replace('+', 'p') + '.json.gz'), 'wt') as fh:
            json.dump(new, fh, separators=(',', ':'))
    log(f'cycle done in {round(time.time() - t0, 1)}s: {n_skip} districts unchanged (skipped), {f.n_fetch} fetches, {len(f.errors)} errors, '
        f'{new["n_changed_booths"]} booths changed in {new["n_changed_contests"]} districts since the last publish')
    if args.publish and not changes:
        # nothing new since the last publish; still push in case an earlier push failed and a commit is waiting
        try:
            r = subprocess.run('git rev-list --count @{u}..HEAD', shell=True, cwd=root, capture_output=True, text=True, timeout=30)
            pending = int((r.stdout or '0').strip() or 0) if r.returncode == 0 else 0
            if pending:
                r = subprocess.run('git push -q', shell=True, cwd=root, capture_output=True, text=True, timeout=180)
                log(f'nothing new; pushed {pending} waiting commit(s)' if r.returncode == 0 else f'nothing new; push of waiting commit failed: {(r.stderr or r.stdout).strip()[-300:]}')
            else:
                log('nothing new to publish')
        except Exception as e:  # noqa
            log(f'nothing new to publish ({e})')
    return new


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--base', default=DEFAULT_BASE, help='results index page for the election')
    ap.add_argument('--election-id', default='vic2026')
    ap.add_argument('--out', default=os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'site', 'data', 'live'))
    ap.add_argument('--loop', type=int, default=0, help='seconds between cycles (0 = run once)')
    ap.add_argument('--once', action='store_true')
    ap.add_argument('--delay', type=float, default=0.8, help='seconds between page fetches (the VEC rate-limits with HTTP 999)')
    ap.add_argument('--districts', default='', help='comma-separated district slugs to limit to')
    ap.add_argument('--fixtures', default='', help='offline: JSON of {url path: html} instead of the network')
    ap.add_argument('--no-snapshots', action='store_true')
    ap.add_argument('--no-lc', action='store_true', help='skip the upper-house (Legislative Council) region pages')
    ap.add_argument('--lc-base', default='', help='upper-house results index (default: --base with district-election-page -> region-election-page)')
    ap.add_argument('--publish', action='store_true', help='after each cycle, git commit and push the feed (for a GitHub Pages site)')
    ap.add_argument('--publish-every', type=float, default=90, help='during a sweep, publish what has changed so far at most this often (seconds; 0 = only at the end of each sweep)')
    ap.add_argument('--publish-cmd', default='', help='shell command to run after each cycle instead of the git push')
    args = ap.parse_args(argv)
    args.out = os.path.abspath(args.out)
    os.makedirs(args.out, exist_ok=True)
    def log(msg):
        print(time.strftime('%H:%M:%S'), msg, flush=True)
    if args.base == 'auto':
        # find this year's results page from the VEC's results hub (the exact slug is only known once it is published)
        year = re.sub(r'\D', '', args.election_id) or str(datetime.date.today().year)
        hub = Fetcher('https://www.vec.vic.gov.au/results/state-election-results', delay=0).get('https://www.vec.vic.gov.au/results/state-election-results')
        m = re.search(r'href="([^"]*' + year + r'[^"]*state-election-results[^"]*)"', hub or '')
        args.base = ('https://www.vec.vic.gov.au' + m.group(1) if m.group(1).startswith('/') else m.group(1)) if m else DEFAULT_BASE.replace('2026', year)
        log(f'results page: {args.base}' + ('' if m else ' (guessed; not found on the hub yet)'))
    while True:
        try:
            run_cycle(args, log)
        except KeyboardInterrupt:
            raise
        except Exception as e:  # keep polling through the night whatever happens
            import traceback; traceback.print_exc()
            log(f'cycle failed: {e}')
        if not args.loop or args.once:
            break
        log(f'sleeping {args.loop}s')
        try:
            time.sleep(args.loop)
        except KeyboardInterrupt:
            break


if __name__ == '__main__':
    main()
