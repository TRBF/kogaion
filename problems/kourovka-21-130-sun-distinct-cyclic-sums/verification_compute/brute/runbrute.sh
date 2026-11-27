#!/bin/bash
cd "$(dirname "$0")"
run(){ for part in 0 1 2 3; do ./brute $1 $2 $3 $part 4 & done; wait; }
for n in 3 4 5 6 7 8 9 10 11 12; do run 5 2 $n; done
for n in 3 4 5 6 7 8 9 10 11 12; do run 3 3 $n; done
for n in 3 4 5 6; do run 7 2 $n; done
for p in 17 19 23; do for n in 3 4 5 6 7 8 9; do run $p 1 $n; done; done
