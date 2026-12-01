#!/bin/bash
# Upper-house projection runner: re-runs analysis/lc2026/lcproj.py on the latest count and writes site/data/live/lc_proj.json
# (atomically, via a temp file). DRAWS = noise draws per scenario (12 scenarios); on the Mac 12 takes ~7 min, 24 ~13 min.
# Usage: tools/lc_proj_run.sh            (or: DRAWS=4 tools/lc_proj_run.sh)
cd "$(dirname "$0")/../analysis/lc2026" || exit 1
python3 lcproj.py ../../site/data ../../site/data/live/lc_proj.tmp.json cards_vic2026_lc.json "${DRAWS:-12}" > lc_proj_run.log 2>&1 \
  && mv ../../site/data/live/lc_proj.tmp.json ../../site/data/live/lc_proj.json && echo "lc_proj.json updated $(date)" >> lc_proj_run.log
