#!/bin/bash
# Counting-chain certificates: for n = n1..n2 prove h_s(n,k) <= floor((|V|-1)/c) by DRAT (hm_verify threshold mode).
# A full chain from n1 = sk+1 to n2 proves chi(KG_s(n,k)) = n-sk+s for all n in [sk, n2] by the star-removal lemma.
P=/data/code/conjecturesgobrr/.venv/bin/python
D=/data/code/conjecturesgobrr/problems/meunier-stable-kneser-chromatic-number/compute
s=$1; k=$2; n1=$3; n2=$4
for n in $(seq $n1 $n2); do
  st=$(date +%s); out=$(timeout ${5:-3000} $P $D/hm_verify.py $s $k $n -1 2>&1 | tail -1); echo "$out wall=$(( $(date +%s)-st ))s"
  echo "$out" | grep -q "'counting_proof': True" || { echo "CHAIN BROKEN at n=$n"; break; }
done
