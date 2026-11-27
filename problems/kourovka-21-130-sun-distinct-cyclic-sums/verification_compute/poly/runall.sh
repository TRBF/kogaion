#!/bin/bash
P=/data/code/conjecturesgobrr/.venv/bin/python3
cd "$(dirname "$0")"
# cyc0: all deficit monomials, n = 8..12
for n in 8 9 10 11 12; do for k in $(seq 0 $((n-2))); do t=""; for i in $(seq 0 $((n-2))); do if [ $i = $k ]; then t="$t $((n-3))"; else t="$t $((n-2))"; fi; done; $P vdriver.py cyc0 $n $t; done; done
# cyc certificate rows
$P vdriver.py cyc 6 5 5 4 2 5 3
$P vdriver.py cyc 8 7 7 7 7 7 6 4 3
$P vdriver.py cyc 10 9 9 9 9 9 9 9 7 8 2
$P vdriver.py cyc 12 11 11 11 11 11 11 11 11 11 11 9 1
