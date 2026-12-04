#!/bin/bash
# One command for the count (1 Dec 2026): the VEC feed and the upper-house projection, side by side.
#   bash "/Users/windles/Documents/Election Analyser/tools/count.sh"      (works from any folder)
# - live/vec_live.py polls the VEC every 5 minutes (lower and upper house) and publishes each cycle; its publish step also
#   commits site/data/live/lc_proj.json, so the projection rides along with the feed (one pusher, no git races).
# - tools/lc_proj_loop.py checks every 10 minutes and re-runs the upper-house projection when the upper-house count has grown.
# - tools/calib_loop.py checks every 10 minutes and refits the preference flows (site/data/calib_2026.json) when the two-candidate counts have
#   grown, adopting a refit only past its guardrails; the feed's publish step pushes it with the next sweep.
# The Mac is kept awake while it runs (caffeinate). Ctrl-C stops everything. Stop any vec_live.py already running in another window first, or the VEC gets polled twice.
cd "$(dirname "$0")/.." || exit 1
PUB='git add site/data/live/latest.json site/data/live/status.json site/data/live/changes.json && { [ ! -f site/data/live/lc_latest.json ] || git add site/data/live/lc_latest.json; } && { [ ! -f site/data/live/lc_proj.json ] || git add site/data/live/lc_proj.json; } && { [ ! -f site/data/calib_2026.json ] || git add site/data/calib_2026.json; } && (git diff --cached --quiet || (git commit -q -m "live feed $(date -u +%Y-%m-%dT%H:%M:%S+00:00)" && git push -q))'
trap 'echo; echo "stopping the feed and the projection"; kill 0' INT TERM
# keep the Mac awake while this runs (the screen can still sleep); caffeinate stops by itself when this script ends
command -v caffeinate >/dev/null && caffeinate -ims -w $$ &
python3 -u live/vec_live.py --loop 300 --publish --publish-cmd "$PUB" 2>&1 | while IFS= read -r l; do echo "[feed] $l"; done &
python3 -u tools/lc_proj_loop.py --no-push 2>&1 | while IFS= read -r l; do echo "[upper-house projection] $l"; done &
python3 -u tools/calib_loop.py 2>&1 | while IFS= read -r l; do echo "[preference refit] $l"; done &
echo "Running from $(pwd): the VEC feed every 5 minutes, the upper-house projection and the preference-flow refit checked every 10 (log: tools/calib/refit_log.md). Ctrl-C stops all three."
wait
