#!/bin/bash
# Second pass: larger exhaustive k-ranges and more random samples (cyclic groups).
cd "$(dirname "$0")"
export OMP_NUM_THREADS=${T:-5}
STREAM=$1; shift
for G in "$@"; do
  out=ext/pass2_Z$G.out; : > $out
  N=$G; prime=1; for ((d=2; d*d<=N; d++)); do [ $((N%d)) -eq 0 ] && prime=0; done
  if [ $prime -eq 1 ]; then timeout 1500 ./sun ksub 9 10 1 $G >> $out 2>&1; else timeout 1200 ./sun ksub 9 9 0 $G >> $out 2>&1; fi
  timeout 1200 ./sun dsub 7 8 $G >> $out 2>&1
  for ((k=6; k<=N-3; k++)); do
    c=1000000; [ $k -gt $((N-7)) ] && c=100000
    timeout 600 ./sun rand $k $c $((k+1000)) $G 2>&1 | grep -E "k=|FAIL" >> $out
  done
done
echo DONE >> ext/PASS2_$STREAM
