#!/bin/bash
# 2026 state vote re-cut onto 2024 federal divisions. Re-stage latest.json first, then: bash /tmp/claude-0/sp/fed/run.sh
set -e; cd /tmp/claude-0/sp
curl -s -o /dev/null localhost:8765/ || (cd eba/site && nohup python3 -m http.server 8765 >/dev/null 2>&1 & sleep 1)
python3 fed/fedmap.py && node fed/fedtcp.mjs | grep -v agent-proxy | head -3 && python3 fed/fedcmp.py | tail -4
cd social && python3 batch76.py && node render.mjs && echo "card: social/out/h37_federal_recut.png"
