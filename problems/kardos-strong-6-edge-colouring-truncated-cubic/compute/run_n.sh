#!/bin/bash
# usage: run_n.sh n mod   -> runs geng res/mod for res=0..mod-1 in parallel (mod processes)
n=$1; mod=$2; G=/data/code/conjecturesgobrr/tools/nauty2_8_9/geng; PY=/data/code/conjecturesgobrr/.venv/bin/python
cd "$(dirname "$0")"
for ((r=0;r<mod;r++)); do
  ( $G -cq -d3 -D3 $n $r/$mod | $PY tsat.py $n $r runs/n${n}_${r}of${mod}.json 2>> runs/n${n}_unsat.log ) &
done
wait
