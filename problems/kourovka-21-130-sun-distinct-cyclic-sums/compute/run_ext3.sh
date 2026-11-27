#!/bin/bash
# pass 3: non-cyclic groups of order 45, 49 with automorphism reduction: |A|=8 and |G\A| in 7..8
cd "$(dirname "$0")"
export OMP_NUM_THREADS=${T:-5} GENSYM=1
until [ -f ext/ALLDONE ]; do sleep 15; done
for G in "7 7" "3 15"; do
  tag=$(echo $G | tr ' ' 'x'); out=ext/pass3_$tag.out; : > $out
  timeout 1500 ./sun ksub 8 8 0 $G >> $out 2>&1
  timeout 1500 ./sun dsub 7 8 $G >> $out 2>&1
done
echo DONE > ext/PASS3
