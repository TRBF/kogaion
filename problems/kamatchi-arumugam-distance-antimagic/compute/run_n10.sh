#!/bin/bash
# n=10: every graph (geng 10, connected or not), split into 8 residue classes.
# each twin-free graph: K=1024 random labellings sampled (succ count = hardness estimate), certificate printed.
cd "$(dirname "$0")"; G=/data/code/conjecturesgobrr/tools/nauty2_8_9/geng
for i in 0 1 2 3 4 5 6 7; do
  ( $G -q 10 $i/8 | ./dal 1024 $((1000+i)) 1 0 | xz -1 > n10/part$i.txt.xz ) 2> n10/part$i.err &
done
wait
