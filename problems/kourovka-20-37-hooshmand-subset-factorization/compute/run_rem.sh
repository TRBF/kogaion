#!/bin/bash
# Run factor.py on the "remaining" a (after maximal-subgroup filter, from list_groups.out) per group; 4 parallel
cd "$(dirname "$0")"
cat <<'L' | xargs -P 4 -L 1 bash -c 'i=$0; timeout 3000 /data/code/conjecturesgobrr/.venv/bin/python factor.py groups/g$i.json results_rem_g$i.json --a "$@" > logs/rem_g$i.log 2>&1'
4 35 70 140
7 35 40 70 80 91 104 140 160
9 28 35 56 70 105 120 123 140
10 28 33 66 77 84 86 154 172
11 69 92 94 138 141 184 188
12 35 40 70 75 80 105 120 140 210 240
13 26 52 78 104 156 200
14 36 39 78 117 156 159 212 234
L
