#!/bin/bash
# n=13: connected graphs with 7 <= every degree <= 8 (restricted; full delta>=7 is ~1.5e10 graphs)
cd "$(dirname "$0")"
G=/data/code/conjecturesgobrr/tools/nauty2_8_9/geng
MOD=${MOD:-200}; P=${P:-3}
seq 0 $((MOD-1)) | xargs -P $P -I{} sh -c "[ -f n13/done_{} ] || ( $G -cq -d7 -D8 13 {}/$MOD | ./rc2ls 2000000 50 \$((1000+{})) > n13/out_{} 2> n13/err_{} && touch n13/done_{} )"
