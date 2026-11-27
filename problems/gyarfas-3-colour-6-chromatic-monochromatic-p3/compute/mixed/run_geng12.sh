#!/bin/bash
# n=12, KY bound |E|>=32, |E|<=36, mindeg>=5, connected; 240 parts on 6 workers
G=/data/code/conjecturesgobrr/tools/nauty2_8_9/geng
n=12; mod=240
seq 0 $((mod-1)) | xargs -P 6 -I{} sh -c "$G -q -c -d5 $n 32:36 {}/$mod | ./chi6filter 5 > out/p12/chi6_{}.g6 2> out/p12/chi6_{}.log"
cat out/p12/chi6_*.g6 > out/chi6_n12.g6
wc -l out/chi6_n12.g6
