#!/bin/bash
# exhaustive n=12, delta>=6 connected graphs, split into MOD parts, P parallel
cd "$(dirname "$0")"
G=/data/code/conjecturesgobrr/tools/nauty2_8_9/geng
MOD=${MOD:-120}; P=${P:-3}
seq 0 $((MOD-1)) | xargs -P $P -I{} sh -c "[ -f n12/done_{} ] || ( $G -cq -d6 12 {}/$MOD | ./rc2ls 2000000 50 {} > n12/out_{} 2> n12/err_{} && touch n12/done_{} )"
