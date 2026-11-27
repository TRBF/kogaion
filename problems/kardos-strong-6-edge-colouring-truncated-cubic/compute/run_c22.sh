#!/bin/bash
# n=22 in 240 chunks, 12 at a time
cd "$(dirname "$0")"; mkdir -p cruns22
G=/data/code/conjecturesgobrr/tools/nauty2_8_9/geng
seq 0 239 | xargs -P 12 -I{} bash -c "[ -s cruns22/{}.err ] && grep -q secs cruns22/{}.err && exit 0; s=\$(date +%s); $G -cq -d3 -D3 22 {}/240 | ./tcol -l50000 > cruns22/{}.out 2> cruns22/{}.err; echo secs \$((\$(date +%s)-s)) >> cruns22/{}.err"
