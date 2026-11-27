#!/bin/bash
# DRAT-certify h_s(n,k) for chains using values from CP-SAT scan files; usage: hm_chain_verify.sh scanfile
P=/data/code/conjecturesgobrr/.venv/bin/python
D=/data/code/conjecturesgobrr/problems/meunier-stable-kneser-chromatic-number/compute
grep -o 's=[0-9]* k=[0-9]* n=[0-9]* .*HM=[0-9]*(OPTIMAL\|s=[0-9]* k=[0-9]* n=[0-9]* .*HM=0(INFEASIBLE' $1 | sed -E 's/s=([0-9]+) k=([0-9]+) n=([0-9]+) .*HM=([0-9]+)\(.*/\1 \2 \3 \4/' | while read s k n h; do
  timeout 3000 $P $D/hm_verify.py $s $k $n $h
done
