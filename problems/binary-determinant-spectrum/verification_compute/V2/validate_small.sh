#!/bin/sh
# Compare min-greedy (production) vs max-greedy enumerator on small orders; print value sets.
S=${TMPDIR:-/tmp}
for nt in "8 12" "8 19" "9 41" "9 30" "10 103" "10 90"; do
  set -- $nt; n=$1; T=$2
  a=0; while [ $a -le $((n/2)) ]; do
    ./genum2min $n $T $a 0 1 0 /dev/null 1 conj_n$n.txt out/mv_n${n}_a$a.inv 2>/dev/null
    ./genum2 $n $T $a 0 1 0 /dev/null 0 conj_n$n.txt out/xv_n${n}_a$a.inv 2>/dev/null
    a=$((a+1))
  done
  cat out/mv_n${n}_a*.inv | awk '{NF=9;print}' | sort -u > $S/va
  cat out/xv_n${n}_a*.inv | awk '{NF=9;print}' | sort -u > $S/vb
  echo "n=$n T=$T classes $(wc -l < $S/va) values: $(cut -d' ' -f1 $S/va | sort -nu | tr '\n' ' ')"
  diff -q $S/va $S/vb >/dev/null && echo "  min-greedy == max-greedy invariant classes" || echo "  DIFFER"
  rm -f out/mv_n${n}_a*.inv out/xv_n${n}_a*.inv
done
