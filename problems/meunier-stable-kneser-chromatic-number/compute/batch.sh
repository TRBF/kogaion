#!/bin/bash
# runs plain (no lemma) UNSAT checks for chi-1 colours on the instance list in $1, P parallel
D=/data/code/conjecturesgobrr/problems/meunier-stable-kneser-chromatic-number/compute
cat $1 | xargs -P ${2:-3} -L1 bash -c 'c=$(($2-$0*$1+$0-1)); timeout 4000 '$D'/run.sh $0 $1 $2 $c 1500 > /dev/null 2>&1'
