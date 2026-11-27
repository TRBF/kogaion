#!/bin/bash
# Extended search for |G| = 43..53 (exhaustive small |A|, exhaustive small complements, random, structured)
cd "$(dirname "$0")"
T=${T:-6}
export OMP_NUM_THREADS=$T
for G in "43" "47" "53" "45" "49" "51" "3 15" "7 7"; do
  tag=$(echo $G | tr ' ' 'x'); out=ext/G$tag.out; : > $out
  set -- $G; N=1; for m in "$@"; do N=$((N*m)); done
  prime=0; if [ $# -eq 1 ]; then prime=1; for ((d=2; d*d<=N; d++)); do [ $((N%d)) -eq 0 ] && prime=0; done; fi
  KS=8; [ $# -gt 1 ] && KS=7
  echo "=== G=$G N=$N" >> $out
  GENSYM=1 timeout 1800 ./sun ksub 3 $KS $prime $G >> $out 2>&1
  GENSYM=1 timeout 1800 ./sun dsub 1 6 $G >> $out 2>&1
  for ((k=6; k<=N-3; k++)); do
    if [ $# -eq 1 ]; then c=300000; [ $k -gt $((N-7)) ] && c=30000; else c=100000; [ $k -gt $((N-12)) ] && c=3000; fi
    timeout 900 ./sun rand $k $c $k $G 2>&1 | grep -E "k=|FAIL" >> $out
  done
  python3 struct_gen.py $G 2>>$out | timeout 1800 ./sun stdin $G >> $out 2>&1
done
echo DONE >> ext/ALLDONE
