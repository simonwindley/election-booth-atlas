#!/bin/bash
# 2026 state vote re-cut onto 2024 federal divisions. Re-stage latest.json first, then: bash /tmp/claude-0/sp/fed/run.sh
# Default sharing method 'local' (each piece of a split district takes its own booths' lean); 'pop' = even district mix, for the sensitivity check.
set -e; cd /tmp/claude-0/sp
cp "/mnt/user-data/uploads/Election Analyser/site/data/live/latest.json" eba/site/data/live/latest.json
curl -s -o /dev/null localhost:8765/ || (cd eba/site && setsid nohup python3 -m http.server 8765 >/dev/null 2>&1 & sleep 1)
for m in pop local; do python3 fed/fedmap2.py $m && node fed/fedtcp.mjs $m | grep -v agent-proxy; done
cp fed/fed_fp_local.json fed/fed_fp.json && cp fed/fed_tcp_local.json fed/fed_tcp.json
python3 fed/fedcmp.py | tail -3
cd social && python3 batch76.py && node render.mjs && echo "card: social/out/h37_federal_recut.png"
