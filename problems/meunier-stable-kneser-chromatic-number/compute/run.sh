#!/bin/bash
# usage: run.sh s k n c [timeout_sec]  -> solves with cadical + DRAT, checks with drat-trim
s=$1; k=$2; n=$3; c=$4; T=${5:-3600}; OPT=$6
D=/data/code/conjecturesgobrr/problems/meunier-stable-kneser-chromatic-number/compute
R=/data/code/conjecturesgobrr/tools
tag=s${s}_k${k}_n${n}_c${c}${OPT:+_$OPT}
mkdir -p $D/runs; cd $D/runs
/data/code/conjecturesgobrr/.venv/bin/python $D/encode.py $s $k $n $c $tag.cnf $OPT > $tag.log
start=$(date +%s.%N)
timeout $T $R/cadical/build/cadical -q $tag.cnf $tag.drat> $tag.sol; rc=$?
[ $rc -ne 20 ] && rm -f $tag.drat
end=$(date +%s.%N)
echo "cadical rc=$rc time=$(echo "$end-$start"|bc)s" >> $tag.log
if [ $rc -eq 20 ]; then
  start=$(date +%s.%N)
  timeout $((T*3)) $R/drat-trim/drat-trim $tag.cnf $tag.drat -t $((T*3)) > $tag.dratcheck 2>&1
  end=$(date +%s.%N)
  echo "drat-trim: $(grep -E 's (VERIFIED|NOT VERIFIED)|s DERIVATION' $tag.dratcheck | head -2 | tr '\n' ' ') time=$(echo "$end-$start"|bc)s" >> $tag.log
  xz -f -T1 $tag.drat 2>/dev/null || rm -f $tag.drat
fi
cat $tag.log
