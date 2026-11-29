"""Download the registered how-to-vote cards (PDFs) listed in a VEC register capture.

    python3 tools/fetch_htv.py raw/htv/register_2022.json raw/htv/2022      # the 2022 cards
    python3 tools/fetch_htv.py site/data/live/daily.json raw/htv/2026        # the 2026 cards as captured by live/vec_daily.py

Needs internet access (run on the Mac). Skips files already downloaded, so it can be re-run as more cards
register. Writes <out>/<registration>.pdf and <out>/index.json (registration -> card details + file).
"""
import sys, os, json, time, re, urllib.request, urllib.parse

UA = 'ElectionBoothAtlas/1.0 (how-to-vote card archive; personal research)'


def main(src, out, sleep=3.0, only=None, max_fails=5, wanted=None):
    j = json.load(open(src))
    cards = j['cards'] if 'cards' in j else (j.get('htv') or {}).get('cards', [])
    # lower-house cards first (the model needs them), seats named in --only before everything else
    pri = lambda c: (0 if only and (c.get('contest_id') in only) else 1, 0 if c.get('house', 'LA') == 'LA' else 1)
    cards = sorted(cards, key=pri)
    if wanted:   # just these registrations, in this order (e.g. the fewest PDFs that cover every lower-house card)
        by = {}
        for c in cards: by.setdefault(str(c.get('registration')), c)
        cards = [by[r] for r in wanted if r in by]
    os.makedirs(out, exist_ok=True)
    index_path = os.path.join(out, 'index.json')
    index = json.load(open(index_path)) if os.path.exists(index_path) else {}
    done = fails = streak = 0
    for c in cards:
        if not c.get('pdf') or not c.get('registration'):
            continue
        reg = str(c['registration'])
        path = os.path.join(out, f'{reg}.pdf')
        if os.path.exists(path) and os.path.getsize(path) > 0:
            index[reg] = {**c, 'file': os.path.basename(path)}
            continue
        url = c['pdf'].replace('\\', '/')
        url = urllib.parse.quote(url, safe=':/?&=%')
        try:
            req = urllib.request.Request(url, headers={'User-Agent': UA})
            with urllib.request.urlopen(req, timeout=60) as r:
                data = r.read()
            if not data.startswith(b'%PDF'):
                print(f'  not a PDF: {reg} {url[:90]}'); fails += 1; continue
            open(path, 'wb').write(data)
            index[reg] = {**c, 'file': os.path.basename(path)}
            done += 1; streak = 0
            if done % 25 == 0:
                print(f'  {done} downloaded...')
                json.dump(index, open(index_path, 'w'), indent=0)
            time.sleep(sleep)
        except Exception as e:
            print(f'  failed {reg}: {e}'); fails += 1; streak += 1
            if streak >= max_fails:
                # HTTP 999 and friends: the site is refusing us. Stop rather than keep knocking; re-run later and it resumes.
                print(f'  {streak} failures in a row: the site is refusing requests, so stopping. Wait a while (an hour or so) and re-run; finished files are kept.')
                break
            time.sleep(sleep * 4)
    json.dump(index, open(index_path, 'w'), indent=0)
    print(f'{done} downloaded this run, {fails} failed, {len(index)} in {index_path}')


if __name__ == '__main__':
    import argparse
    ap = argparse.ArgumentParser(); ap.add_argument('src'); ap.add_argument('out')
    ap.add_argument('--sleep', type=float, default=3.0, help='seconds between downloads (be polite; the VEC returns HTTP 999 when we go too fast)')
    ap.add_argument('--only', default='', help='comma-separated contest ids to fetch first, e.g. vic-williamstown,vic-prahran')
    ap.add_argument('--max-fails', type=int, default=5)
    ap.add_argument('--list', default='', help='JSON list of registration numbers to fetch, in order (e.g. raw/htv/priority_2026.json)')
    a = ap.parse_args()
    main(a.src, a.out, a.sleep, set(x for x in a.only.split(',') if x), a.max_fails, [str(x) for x in json.load(open(a.list))] if a.list else None)
