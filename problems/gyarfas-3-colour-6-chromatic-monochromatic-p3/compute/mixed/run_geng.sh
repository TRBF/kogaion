#!/bin/bash
# usage: run_geng.sh n [mod]   -> chi>=6 graphs, connected, mindeg>=5, |E| in [ceil(5n/2),3n]
G=/data/code/conjecturesgobrr/tools/nauty2_8_9/geng
n=$1; mod=${2:-1}
lo=$(( (5*n+1)/2 )); hi=$((3*n))
for ((r=0;r<mod;r++)); do
  ( $G -q -c -d5 $n $lo:$hi $r/$mod | ./chi6filter 5 > out/chi6_n${n}_${r}of${mod}.g6 2> out/chi6_n${n}_${r}of${mod}.log ) &
done
wait
cat out/chi6_n${n}_*of${mod}.g6 > out/chi6_n${n}.g6
wc -l out/chi6_n${n}.g6
