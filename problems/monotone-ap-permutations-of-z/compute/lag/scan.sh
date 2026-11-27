#!/bin/bash
# usage: scan.sh num den mode n1 n2 ...   (stops at first UNSAT)
cd /data/code/conjecturesgobrr/problems/monotone-ap-permutations-of-z/compute
num=$1; den=$2; mode=$3; shift 3
for n in "$@"; do
  r=$(ulimit -v 3000000; timeout ${TLIM:-1500} /data/code/conjecturesgobrr/.venv/bin/python lag/lag_window.py $n $num $den $mode 2>&1)
  echo "$r" | grep -v ORDER; [ -z "$r" ] && echo "n=$n TIMEOUT/ERR"
  echo "$r" | grep ORDER > out/lag_order_${num}_${den}_${mode}_n$n.json 2>/dev/null || rm -f out/lag_order_${num}_${den}_${mode}_n$n.json
  echo "$r" | grep -q UNSAT && break
done
