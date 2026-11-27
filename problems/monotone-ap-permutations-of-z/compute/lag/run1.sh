#!/bin/bash
# usage: run1.sh n num den mode [solver] [cnf] [proof]   -> appends to out/lag_results.log
cd /data/code/conjecturesgobrr/problems/monotone-ap-permutations-of-z/compute
n=$1; num=$2; den=$3; mode=$4; solver=${5:-cadical195}
r=$(ulimit -v 3500000; timeout ${TLIM:-3600} /data/code/conjecturesgobrr/.venv/bin/python lag/lag_stream.py $n $num $den $mode $solver ${6:--} $7 2>&1)
st=$?
line=$(echo "$r" | grep -v ORDER)
[ -z "$line" ] && line="n=$n lam=$num/$den mode=$mode solver=$solver: TIMEOUT/ERROR exit=$st"
echo "$line" | tee -a out/lag_results.log
echo "$r" | grep ORDER | sed 's/^ORDER //' > out/orders/lag_${num}_${den}_${mode}_n${n}.json
[ -s out/orders/lag_${num}_${den}_${mode}_n${n}.json ] || rm -f out/orders/lag_${num}_${den}_${mode}_n${n}.json
