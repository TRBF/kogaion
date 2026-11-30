#!/bin/bash
# n=10: every graph (geng 10, connected or not), split into 16 residue classes (geng res/mod).
# each twin-free graph: K=64 random labellings sampled (succ count = hardness estimate), then
# random/local/exact fallback; certificate printed. Twin lines printed as "<g6> T".
# Resumable: a part is skipped if n10/partI.done exists.
cd "$(dirname "$0")"; ROOT=$(cd ../../.. && pwd); G=$ROOT/tools/nauty2_8_9/geng
mkdir -p n10
for i in $(seq 0 15); do
  [ -f n10/part$i.done ] && continue
  ( $G -q 10 $i/16 | ./dal 64 $((1000+i)) 1 0 | xz -1 > n10/part$i.txt.xz ) 2> n10/part$i.err && touch n10/part$i.done &
done
wait
