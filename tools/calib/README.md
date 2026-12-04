# Preference-flow recalibration (2026)

The site's 2026 flows are the 2026 blend (`data/pref_flows.json`) times calibration multipliers.
`data/calib_2026.json`, when present, supplies those multipliers and the language adjustment; without it the
built-in values in `app.html` (CALIB_2026, LOCAL_2026) stand.

## Refit
1. `python3 make_fitpage.py` builds `site/index_fit.html` from `site/index.html` (exposes model internals as
   `window.__fed`; lets `simulateCount` replay the VEC's exclusion order). Run from the repo root (paths are relative to it).
2. Serve `site/` on :8765, then `node calib_fit.mjs site/data/live/latest.json calib_2026_candidate.json`.
3. Read the diagnostics: `beatsCurrentOutOfSample` (4-fold cross-validation by seat), the parameter changes,
   head-to-head flows, and seat errors. Only copy the candidate to `site/data/calib_2026.json` after review.

Data used: the VEC's two-candidate counts by booth (seats with no distribution yet), and every published full
distribution of preferences (each exclusion's transfer split plus the final result; final weighted x20).

## Test on 2022 (`test_dop_2022.mjs`)
Fit on half the 2022 distributions, test on the rest (3 splits). Starting flows (2018/2019): final margin error
1.38 points, wrong final two in 4 seats; fitted on transfers + finals: 1.21 points, 1 seat; transfer splits 7.0 -> 6.2.

## Self-correction (in `projectSeat`)
Where the VEC counts the model's pair, counted ballots are used as they are; the model's miss on those booths'
own first preferences corrects the uncounted remainder, scaled by counted/(counted+5000), at half weight for
postal, early and absent votes.

## Seat tilt (in `projectSeat`, seats where the VEC counts a different pair from the model)
`seatTilt` fits theta so the model, forced to the VEC's pair on its counted booths' own first preferences, matches the
counted split; flows into the first of that pair's party are scaled by exp(theta x w), w = counted/(counted+10000),
and the whole count is run again. If the tilted count lands on the VEC's pair, the hybrid (real ballots + additive
self-correction, untilted flows) takes over as usual.

Tests (count to 10:50 pm Sun 29 Nov, 88 seats; `test_holdout_booths.mjs`): a seat's miss on half its booths correlates
0.41 with its miss on the other half; held-out error 1.27 (none) -> 1.08 additive / 1.076 tilt at k=10000
(k=5000 1.09-1.11, k=40000 1.12). `test_tilt_2022.mjs`: a tilt learned from each 2022 seat's final result leaves the
earlier transfers unchanged (6.99 -> 6.95) and gets the final pair right in 48/48 seats (46 without) - partly circular,
as it learns from the true final pair.

A Greens-strength parameter (flows to GRN scaled by the district's 2022 Greens vote) was tried in the fitter: it fitted
to 0; the plain refit's Liberal->Greens flow already fixes the Labor v Greens seats.

## Automatic refit (`tools/calib_loop.py`, started by `tools/count.sh`)
Checks every 10 minutes. A refit is due an hour after the last one if the VEC's two-candidate counts have grown (0.2%+), after 20 minutes
if they've grown 2%+, or at once when a new full distribution is published. It runs `make_fitpage.py` and `calib_fit.mjs` (site/ served on a
spare port from 8799; `CALIB_PORT`) on a copy of the feed, and adopts the candidate only if it beats the calibration in force out of sample at
all three smoothing settings and by 0.01+ points at the chosen one, no multiplier moves by more than 2x and the language term by no more than
0.15, the sanity check passes, there are 20+ seats of counts, and the last adoption was an hour or more ago. Before adopting,
`calib_impact.mjs` projects every seat under both calibrations; the log lists the flows that moved and every seat that changes hands, status
or share by a point. On adoption: `site/data/calib_2026.json` (pushed by the feed's next full sweep), a dated copy in `history/`.
Log: `refit_log.md` (readable) and `refit_log.jsonl`. Candidates in `runs/` (git-ignored). The site shows "Preference flows last refit ..."
in the count by count and the projection's "How it's built".
Try it without adopting: `python3 tools/calib_loop.py --once --force --dry-run`. Roll back: copy a file from `history/` over
`site/data/calib_2026.json`.
