#!/bin/bash
# usage: solve.sh s k n c [opts...] ; own CNF, cadical+DRAT, drat-trim, kissat cross-check
D=/data/code/conjecturesgobrr/problems/meunier-stable-kneser-chromatic-number/verification_compute
R=/data/code/conjecturesgobrr/tools
s=$1;k=$2;n=$3;c=$4;shift 4; O="$*"; tag=v_s${s}_k${k}_n${n}_c${c}$(echo $O|tr ' ' '_' | sed 's/^./_&/')
mkdir -p $D/w; cd $D/w
/data/code/conjecturesgobrr/.venv/bin/python $D/vkg.py $s $k $n $c $tag.cnf $O
t0=$(date +%s.%N); timeout ${T:-3000} $R/cadical/build/cadical -q $tag.cnf $tag.drat > /dev/null; rc=$?; t1=$(date +%s.%N)
echo "$tag cadical rc=$rc t=$(echo "$t1-$t0"|bc)"
if [ $rc -eq 20 ] && [ -z "$NODRAT" ]; then
  timeout ${TD:-6000} $R/drat-trim/drat-trim $tag.cnf $tag.drat -t ${TD:-6000} 2>&1 | tr -d "\r" | grep -E "^s " | sed "s/^/$tag drat: /"
fi
rm -f $tag.drat
if [ -n "$KIS" ]; then timeout ${T:-3000} $R/kissat/build/kissat -q $tag.cnf >/dev/null; echo "$tag kissat rc=$?"; fi
rm -f $tag.cnf
