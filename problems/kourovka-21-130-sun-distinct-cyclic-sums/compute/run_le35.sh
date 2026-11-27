#!/bin/bash
# Exhaustive re-verification for all odd-order abelian groups of order <= 35.
export OMP_NUM_THREADS=10
for n in 3 5 7 9 11 13 15 17 19 21 23 25 27 29 31 33 35; do timeout 3000 ./sun exh2 $n; done
for g in "3 3" "5 5" "3 9" "3 3 3"; do timeout 3000 ./sun exh $g; done
