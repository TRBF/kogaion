#!/bin/bash
# re-run the first a of each list (dropped by a 'shift' bug in the first version of run_rem.sh)
cd "$(dirname "$0")"
cat <<'L' | xargs -P 3 -L 1 bash -c 'i=$0; timeout 3000 /data/code/conjecturesgobrr/.venv/bin/python factor.py groups/g$i.json results_rem2_g$i.json --a "$@" > logs/rem2_g$i.log 2>&1'
4 35
9 28
10 28
11 69
12 35
13 26
14 36
L
