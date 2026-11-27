#!/bin/bash
# Re-check kept DRAT proofs: regenerate CNF with encode.py, compare to stored CNF, audit with cnf_check.py, run drat-trim.
C=/data/code/conjecturesgobrr/problems/meunier-stable-kneser-chromatic-number/compute; R=/data/code/conjecturesgobrr/tools; P=/data/code/conjecturesgobrr/.venv/bin/python
W=/data/code/conjecturesgobrr/problems/meunier-stable-kneser-chromatic-number/verification_compute/w
tag=$1
s=$(echo $tag | sed -E 's/s([0-9]+)_k([0-9]+)_n([0-9]+)_c([0-9]+).*/\1/'); k=$(echo $tag | sed -E 's/s([0-9]+)_k([0-9]+)_n([0-9]+)_c([0-9]+).*/\2/')
n=$(echo $tag | sed -E 's/s([0-9]+)_k([0-9]+)_n([0-9]+)_c([0-9]+).*/\3/'); c=$(echo $tag | sed -E 's/s([0-9]+)_k([0-9]+)_n([0-9]+)_c([0-9]+).*/\4/')
opt=$(echo $tag | sed -E 's/s[0-9]+_k[0-9]+_n[0-9]+_c[0-9]+_?//')
$P $C/encode.py $s $k $n $c $W/r_$tag.cnf $opt > /dev/null
same="nostored"; [ -f $C/runs/$tag.cnf ] && { cmp -s $W/r_$tag.cnf $C/runs/$tag.cnf && same=same || same=DIFF; }
big=$(python3 -c "import math;print(int(math.comb($n,$k)>20000000))")
if [ $big = 1 ]; then chk="skipped(C(n,k)>2e7)"; else
chk=$( [ "$opt" = "nostar" ] && $P $C/cnf_check.py $s $k $n $c $W/r_$tag.cnf nostar 2>&1 | tail -1 | cut -c1-2 || ( [ -z "$opt" ] && $P $C/cnf_check.py $s $k $n $c $W/r_$tag.cnf 2>&1 | tail -1 | cut -c1-2 || echo "n/a($opt)") ); fi
xz -dc $C/runs/$tag.drat.xz > $W/r_$tag.drat
v=$(timeout 3000 $R/drat-trim/drat-trim $W/r_$tag.cnf $W/r_$tag.drat -t 3000 2>&1 | tr -d '\r' | grep -E "^s " | head -1)
echo "$tag stored_cnf=$same cnf_check=$chk drat=[$v]"
rm -f $W/r_$tag.cnf $W/r_$tag.drat
