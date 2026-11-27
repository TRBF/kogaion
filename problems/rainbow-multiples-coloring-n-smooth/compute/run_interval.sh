#!/bin/bash
# usage: run_interval.sh n N  -> generates CNF, runs cadical, checks model independently; deletes CNF if SAT
n=$1; N=$2; d=$(dirname $0); cnf=$d/cnf/i${n}_${N}.cnf
$d/gen_interval $n $N $cnf 2>> $d/interval.log
s=$(date +%s)
timeout ${TO:-1800} /data/code/conjecturesgobrr/tools/cadical/build/cadical -q $cnf > $d/cnf/i${n}_${N}.sol
r=$(head -1 $d/cnf/i${n}_${N}.sol)
echo "n=$n N=$N result='$r' time=$(( $(date +%s)-s ))s" >> $d/interval.log
if [[ "$r" == "s SATISFIABLE" ]]; then
  /data/code/conjecturesgobrr/.venv/bin/python $d/check_interval.py $n $N $cnf.map $d/cnf/i${n}_${N}.sol >> $d/interval.log
  rm -f $cnf $d/cnf/i${n}_${N}.sol
fi
