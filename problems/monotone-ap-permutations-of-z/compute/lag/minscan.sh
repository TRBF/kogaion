#!/bin/bash
# find smallest n (from list) with UNSAT; usage: minscan.sh num den mode n1 n2 ...
cd /data/code/conjecturesgobrr/problems/monotone-ap-permutations-of-z/compute
num=$1; den=$2; mode=$3; shift 3
for n in "$@"; do
  TLIM=20000 lag/run1.sh $n $num $den $mode cadical195 | grep -q UNSAT && break
done
