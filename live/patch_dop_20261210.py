"""Patch live/vec_live.py for the VEC's 2026 distribution-of-preferences page (header cells carry the party; transfer rows read
'N ballot papers transferred from 1st excluded candidate, NAME'; first row 'First preference votes'). Keeps the old format working."""
import sys
p = sys.argv[1]; s = open(p).read()
def rep(old, new):
    global s
    assert s.count(old) == 1, old[:80]; s = s.replace(old, new)
rep("""def parse_distribution(rows):
    if len(rows) < 2:
        return []
    cands = [c for c in rows[0][1:] if c and c.upper() != 'TOTAL']""",
"""def parse_distribution(rows, names=()):
    \"\"\"names: the district's candidate names ('SURNAME, Given'); 2026 header cells add the party after the name, so each header is
    matched to the longest name it starts with.\"\"\"
    if len(rows) < 2:
        return []
    def who(h):
        h = (h or '').strip()
        best = max((n for n in names if h == n or h.startswith(n + ' ')), key=len, default=None)
        return best or h
    cands = [who(c) for c in rows[0][1:] if c and c.upper() != 'TOTAL']""")
rep("""        m = re.match(r'Transfer of ([\\d,]+) ballot papers of (.+?) \\((\\d+)(?:st|nd|rd|th) excluded candidate\\)', r[0]) if r else None
        if m:
            count_no += 1
            excl = m.group(2).strip()""",
"""        m = re.match(r'Transfer of ([\\d,]+) ballot papers of (.+?) \\((\\d+)(?:st|nd|rd|th) excluded candidate\\)', r[0]) if r else None
        m2 = re.match(r'([\\d,]+) ballot papers transferred from (\\d+)(?:st|nd|rd|th) excluded candidate,\\s*(.+)$', r[0].strip()) if r and r[0] else None
        if m or m2:
            count_no += 1
            excl = who((m.group(2) if m else m2.group(3)).strip())
            m = m or m2""")
rep("""            t = next((t for t in parse_html(d4).tables if t and len(t) > 1 and t[1] and t[1][0].lower().startswith('total first preference')), [])
            dop = [{**r, 'candidate_id': cand_ids.get(r.pop('candidate'), None)} for r in parse_distribution(t)]""",
"""            t = next((t for t in parse_html(d4).tables if t and len(t) > 1 and t[1] and t[1][0].lower().startswith(('total first preference', 'first preference'))), [])
            dop = [{**r, 'candidate_id': cand_ids.get(r.pop('candidate'), None)} for r in parse_distribution(t, list(cand_ids))]""")
open(p, 'w').write(s); print('patched', p)
