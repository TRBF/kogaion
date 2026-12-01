#!/bin/sh
# usage: sh run.sh T [NJOBS] [SPLIT] [TIMEOUT_S]
# Runs the V2 enumerator (greedy order + tie-break + parity bound) for n=12 in NJOBS processes.
T=$1; NJ=${2:-3}; SP=${3:-8}; TO=${4:-9000}
cd "$(dirname "$0")"
cc -O2 -DTIE -DPAR -o genum_tp genum.c -lm || exit 1
python3 mkconj.py >/dev/null
mkdir -p out logs
j=0
while [ $j -lt $NJ ]; do
  ( /usr/bin/time perl -e 'alarm shift; exec @ARGV' $TO ./genum_tp 12 $T $j $NJ $SP out/t${T}_j$j.nc 0 conj_n12.txt out/t${T}_j$j.inv > logs/t${T}_j$j.log 2>&1; echo "exit $?" >> logs/t${T}_j$j.log ) &
  j=$((j+1))
done
wait
cat logs/t${T}_j*.log
