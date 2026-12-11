# Scorecard replay (built 9 Dec 2026)
What the Atlas site showed at each moment of the count, rebuilt from git history (github simonwindley/election-booth-atlas):
site code + data as committed before T, and the live feed (site/data/live) as published before T, run through the site's own
dashRows in headless Chromium (replay.py -> dash_at.mjs; served from a git worktree on :8791).
- times.txt: every 30 min on election night (07:30-17:00 UTC 28 Nov), hourly to 30 Nov, then every 3 h.
- out/<T>.json: per seat status, projected final two with shares, counted, countedShare; plus the code and feed commits used.
- Before 13:29 UTC 28 Nov the site had no debug hook (window.__atlas), so those moments use code ddfca520 (13:29 UTC 28 Nov)
  with the feed as published at the time: near-original, flag it.
- provisional_curve.json: [time, formal counted statewide, seats projected, seats agreeing with the 9 Dec projection, seats
  with a baseline, baseline agreeing]. Baseline = leader of the VEC's two-candidate count, else the first-preference leader.
  PROVISIONAL: scored against the 9 Dec projection, not results. Re-score against declared results when they are in.

## Results so far (10 Dec, VEC feed 08:17 UTC): final_pairs_20261210.json
Declared (all Liberal, all projected Liberal and "called"): Brighton, Bulleen, Caulfield, Kew, Malvern, Sandringham, Warrandyte.
Full distributions with final two: Sandringham LIB 66.63 v GRN (ours: LIB v GRN 66.64 on 9 Dec; 66.03 at 9 pm election night),
Narracan LIB 55.82 v ONP (ours 55.90; pair right throughout), Hastings LIB 64.93 v ONP (ours LIB 66.45 v ALP: WRONG FINAL TWO from 3 am
29 Nov on; election night had LIB v ONP). Hastings: our model had Labor 14,164 v One Nation 13,822 with three left (One Nation out by
~340), mainly on Greens' 7,162 votes going ~77% to Labor. The real count kept One Nation ahead of Labor.
