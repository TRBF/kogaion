#!/bin/bash
# n=9: every graph; certificate + exact count of valid labellings for each twin-free graph
cd "$(dirname "$0")"; ROOT=$(cd ../../.. && pwd); G=$ROOT/tools/nauty2_8_9/geng
for i in 0 1 2 3 4 5 6 7; do
  ( $G -q 9 $i/8 | ./dal 64 $((900+i)) 1 1 | xz -1 > n9/part$i.txt.xz ) 2> n9/part$i.err &
done
wait
