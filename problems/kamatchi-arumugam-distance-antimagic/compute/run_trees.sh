#!/bin/bash
# all trees on n vertices (gentreeg), n=1..NMAX; certificate for every twin-free tree; twin lines omitted? no: kept (T)
cd "$(dirname "$0")"; T=/data/code/conjecturesgobrr/tools/nauty2_8_9/gentreeg
NMAX=${1:-20}
for n in $(seq 1 $NMAX); do
  if [ $n -le 16 ]; then
    ( $T -q $n | ./dal 16 $((700+n)) 1 0 | xz -1 > trees/t$n.txt.xz ) 2> trees/t$n.err
  else
    for i in 0 1 2 3 4 5 6 7; do
      ( $T -q $n $i/8 | ./dal 16 $((700+n*10+i)) 1 0 | xz -1 > trees/t${n}_$i.txt.xz ) 2> trees/t${n}_$i.err &
    done; wait
  fi
  echo "n=$n done $(date)"
done
