#!/bin/bash
# usage: run_p.sh k mod par : pieces (connected, one deg-2 vertex, rest cubic) on k vertices, glued via bridge to Z=K4-subdivided
k=$1; mod=$2; par=$3; e=$(( (3*k-1)/2 )); G=/data/code/conjecturesgobrr/tools/nauty2_8_9/geng
cd "$(dirname "$0")"; mkdir -p pruns
seq 0 $((mod-1)) | xargs -P $par -I{} bash -c "grep -qs secs pruns/k${k}_{}.err && exit 0; s=\$(date +%s); $G -cq -d2 -D3 $k $e:$e {}/$mod | ./tcol -p -l50000 > pruns/k${k}_{}.out 2> pruns/k${k}_{}.err; echo secs \$((\$(date +%s)-s)) >> pruns/k${k}_{}.err"
