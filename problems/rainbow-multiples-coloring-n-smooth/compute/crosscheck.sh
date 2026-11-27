#!/bin/bash
# cross-check fiber4 (coset-fibre logic) against fiber3 (generic packing with box footprint) on small n
for n in $(seq 4 48); do for p in 2 3 5 7; do
  [ $((n%p)) -ne 0 ] && continue; R=$((n/p)); [ $R -lt 1 ] && continue
  for a in 2 3; do Q=$((p**a)); L=$((Q/p)); 
    C=""; for i in $(seq 0 $((L-1))); do C="$C $i:0"; done
    r4=$(timeout 60 ./fiber4 $n $p $a | tail -1 | grep -o "solutions=[0-9]*")
    r3=$(timeout 60 ./fiber3 $n "$Q $R" "$C" | tail -1 | grep -o "solutions=[0-9]*")
    echo "n=$n p=$p a=$a fiber4:$r4 fiber3:$r3 $([ "$r4" == "$r3" ] && echo AGREE || echo DIFF)"
  done; done; done
