#!/bin/bash
# all trees on n vertices (gentreeg), n=NMIN..NMAX; certificate for every twin-free tree; trees with twins kept as "<g6> T" for n<=22 only
# gentreeg writes sparse6; copyg -g converts to graph6 (dal reads graph6 only; it silently skips sparse6 lines).
# usage: ./run_trees.sh NMAX [NMIN]  (default 22, 1). Output trees/t<n>[_i].txt.xz (+ .err stats)
cd "$(dirname "$0")"; ROOT=$(cd ../../.. && pwd); T=$ROOT/tools/nauty2_8_9/gentreeg; C=$ROOT/tools/nauty2_8_9/copyg
NMAX=${1:-22}; NMIN=${2:-1}; mkdir -p trees
PT() { if [ $1 -le 22 ]; then echo 1; else echo 0; fi; }  # n>22: omit twin lines (size)
for n in $(seq $NMIN $NMAX); do
  if [ $n -le 16 ]; then
    ( $T -q $n | $C -gq | ./dal 16 $((700+n)) $(PT $n) 0 | xz -1 > trees/t$n.txt.xz ) 2> trees/t$n.err
  else
    for i in $(seq 0 15); do
      ( $T -q $n $i/16 | $C -gq | ./dal 16 $((700+n*100+i)) $(PT $n) 0 | xz -1 > trees/t${n}_$i.txt.xz ) 2> trees/t${n}_$i.err &
    done; wait
  fi
  echo "n=$n done $(date)"
done
