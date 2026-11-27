#!/bin/bash
# usage: run_c.sh n mod [limit]  -> geng res/mod | tcol for all res in parallel
n=$1; mod=$2; L=${3:-50000}; G=/data/code/conjecturesgobrr/tools/nauty2_8_9/geng
cd "$(dirname "$0")"; mkdir -p cruns
for ((r=0;r<mod;r++)); do
  ( s=$(date +%s); $G -cq -d3 -D3 $n $r/$mod | ./tcol -l$L > cruns/n${n}_${r}of${mod}.out 2> cruns/n${n}_${r}of${mod}.err; echo "secs $(( $(date +%s)-s ))" >> cruns/n${n}_${r}of${mod}.err ) &
done
wait
