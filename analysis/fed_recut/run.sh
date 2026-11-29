#!/bin/bash
# 2026 state vote on 2024 federal lines (federal-equivalent version). Re-stage latest.json first, then: bash /tmp/claude-0/sp/fed/run.sh
# Steps: re-cut ('local': split districts keep each piece's booth lean; 'pop' kept as a sensitivity check) -> sitting federal independents ->
# preference model -> compare with 2025 -> card h37. Test of the method on 2022: recut_hist.py + adjust.py + score.py (35/39 with the independent step).
set -e; cd /tmp/claude-0/sp
cp "/mnt/user-data/uploads/Election Analyser/site/data/live/latest.json" eba/site/data/live/latest.json
curl -s -o /dev/null -m 5 localhost:8765/ || { (cd eba/site && setsid nohup python3 -m http.server 8765 >/dev/null 2>&1 < /dev/null &); sleep 1; }
python3 fed/fedmap2.py local && python3 fed/fedmap2.py pop
python3 fed/ind_adjust.py fed/fed_fp_local.json fed/fed_fp_local_ind.json
timeout 200 node fed/histtcp.mjs fed/fed_fp_local_ind.json vic2026 fed/tcp_local_ind.json
cp fed/fed_fp_local_ind.json fed/fed_fp.json && cp fed/tcp_local_ind.json fed/fed_tcp.json
python3 fed/fedcmp.py | tail -2
cd social && python3 batch76.py && timeout 120 node render.mjs && echo "card: social/out/h37_federal_recut.png"
