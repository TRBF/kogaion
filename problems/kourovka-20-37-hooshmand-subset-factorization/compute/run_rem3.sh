#!/bin/bash
# third pass (DLX solver + heuristic ordering) for a values left after SAT-based runs were killed
cd "$(dirname "$0")"
cat <<'L' | xargs -P 2 -L 1 bash -c 'i=$0; timeout 3000 /data/code/conjecturesgobrr/.venv/bin/python factor.py groups/g$i.json results_rem3_g$i.json --a "$@" > logs/rem3_g$i.log 2>&1'
7 35 40 70 80 91 104 140 160
12 105 120 140 210 240
L
