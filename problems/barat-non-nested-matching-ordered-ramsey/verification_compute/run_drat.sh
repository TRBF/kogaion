#!/bin/bash
# usage: run_drat.sh <cnf> <drat.xz> <tag>
D=/data/code/conjecturesgobrr/tools/drat-trim/drat-trim
cd /data/code/conjecturesgobrr/problems/barat-non-nested-matching-ordered-ramsey/verification_compute/drat
xz -dc "$2" > $3.drat
SECONDS=0; $D "$1" $3.drat -t 50000 > $3.out 2>&1
echo "wall $SECONDS s" >> $3.out; command grep -a -E "^s " $3.out > $3.res; rm -f $3.drat
