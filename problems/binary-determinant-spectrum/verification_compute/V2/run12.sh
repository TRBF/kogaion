#!/bin/sh
# usage: sh run12.sh T [timeout_s]   -- production run of genum2 (min-greedy) for n=12, all a, 3 processes
T=$1; TO=${2:-7200}
cd "$(dirname "$0")"
cc -O2 -DMINGREEDY -o genum2min genum2.c -lm || exit 1
python3 mkconj.py > /dev/null
mkdir -p out logs
for grp in "6 3 0" "5 4" "2 1"; do
  ( for a in $grp; do
      /usr/bin/time perl -e 'alarm shift; exec @ARGV' $TO ./genum2min 12 $T $a 0 1 0 out/p_T${T}_a$a.nc 0 conj_n12.txt out/p_T${T}_a$a.inv > logs/p_T${T}_a$a.log 2>&1
      echo "exit $?" >> logs/p_T${T}_a$a.log
    done ) &
done
wait
cat logs/p_T${T}_a*.log
