#!/bin/bash
D=/data/code/conjecturesgobrr/problems/meunier-stable-kneser-chromatic-number/compute
for inst in "2 2 6" "2 2 7" "2 2 8" "2 3 7" "2 3 8" "2 3 9" "2 3 10" "2 3 11" "2 3 12" "2 4 9" "2 4 10" "2 4 11" "2 4 12" "3 3 10" "3 3 11" "3 3 12" "3 3 13" "3 3 14" "3 2 7" "3 2 8" "3 2 9" "5 2 11" "5 2 12" "5 2 13" "4 3 13" "4 3 14" "4 3 15"; do
 set -- $inst; s=$1;k=$2;n=$3; chi=$((n-s*k+s))
 $D/run.sh $s $k $n $((chi-1)) 600 | tail -2 | tr '\n' ' '; echo
 $D/run.sh $s $k $n $chi 600 >/dev/null; /data/code/conjecturesgobrr/.venv/bin/python $D/satcheck.py $s $k $n $chi $D/runs/s${s}_k${k}_n${n}_c${chi}.sol
done
