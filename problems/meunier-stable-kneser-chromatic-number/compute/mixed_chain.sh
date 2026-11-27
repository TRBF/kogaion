#!/bin/bash
# Mixed induction chain for chi(KG_s(n,k)) >= n-sk+s, n = sk+1 .. n2.
# Step n (given step n-1, base n-1 = sk trivially chi = s): (i) counting certificate (hm_verify threshold mode, DRAT),
# else (ii) SAT with nostar lemma (run.sh ... nostar, DRAT). Stops at first failure.
P=/data/code/conjecturesgobrr/.venv/bin/python
D=/data/code/conjecturesgobrr/problems/meunier-stable-kneser-chromatic-number/compute
s=$1; k=$2; n2=$3; T=${4:-2000}; n1=${5:-$((s*k+1))}
for n in $(seq $n1 $n2); do
  st=$(date +%s); out=$(timeout $T $P $D/hm_verify.py $s $k $n -1 2>&1 | tail -1)
  if echo "$out" | grep -q "'counting_proof': True"; then echo "n=$n COUNTING $out wall=$(( $(date +%s)-st ))s"; continue; fi
  c=$((n-s*k+s-1)); st=$(date +%s); r=$($D/run.sh $s $k $n $c $T nostar | tr '\n' ' ')
  if echo "$r" | grep -q "s VERIFIED"; then echo "n=$n SAT_NOSTAR $r wall=$(( $(date +%s)-st ))s"; continue; fi
  echo "n=$n FAILED (counting: $out) (sat: $r)"; break
done
