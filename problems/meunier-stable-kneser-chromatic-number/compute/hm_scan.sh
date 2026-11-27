#!/bin/bash
# HM/alpha scan; each n separately with timeout
P=/data/code/conjecturesgobrr/.venv/bin/python
D=/data/code/conjecturesgobrr/problems/meunier-stable-kneser-chromatic-number/compute
s=$1; k=$2; a=$3; b=$4
for n in $(seq $a $b); do timeout 1900 $P $D/alpha_hm.py $s $k $n $n 1 | cut -c1-230; done
