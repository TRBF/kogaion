#!/bin/bash
# usage: certify.sh file.cnf  -> cadical with DRAT proof, then drat-trim (with core output); proof xz-compressed after
T=/data/code/conjecturesgobrr/tools
f=$1; b=${f%.cnf}
s=$(date +%s.%N)
timeout ${TL:-9000} $T/cadical/build/cadical -q $f $b.drat > $b.cadical.out
e=$(date +%s.%N); echo "$(head -1 $b.cadical.out)  cadical wall $(echo "$e-$s"|bc) s"
s=$(date +%s.%N)
timeout ${TL:-9000} $T/drat-trim/drat-trim $f $b.drat -c $b.core -t 40000 > $b.drattrim.out
e=$(date +%s.%N); echo "$(grep -aoE 's (NOT )?VERIFIED' $b.drattrim.out | tail -1)  drat-trim wall $(echo "$e-$s"|bc) s; proof $(stat -c %s $b.drat) bytes"
xz -T1 -f $b.drat
