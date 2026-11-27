#!/bin/bash
W=/data/code/conjecturesgobrr/problems/meunier-stable-kneser-chromatic-number/verification_compute
/data/code/conjecturesgobrr/.venv/bin/python $W/vkg.py 3 4 17 7 $W/w/my17b.cnf fixmax
t0=$(date +%s); timeout 3600 /data/code/conjecturesgobrr/tools/kissat/build/kissat -q $W/w/my17b.cnf > /dev/null; echo "kissat (3,4,17) c=7 NO lemma, fixmax rc=$? wall=$(( $(date +%s)-t0 ))s"
rm -f $W/w/my17b.cnf
