#!/bin/bash
# run: bash run1.sh tag "name1" "name2" ...
tag=$1; shift
dir=/data/code/conjecturesgobrr/problems/kourovka-21-27-derangement-products/compute
list=""
for n in "$@"; do list="$list\"$n\","; done
list="[${list%,}]"
mkdir -p $dir/out
f=$dir/out/$tag.g
echo "NAMES := $list;; OUTFILE := \"$dir/out/$tag.txt\";; PrintTo(OUTFILE, \"\");;" > $f
echo "Read(\"$dir/derange_pairs.g\");" >> $f
start=$(date +%s)
timeout ${TMO:-3600} /data/code/conjecturesgobrr/tools/gap.sh -o 3g $f < /dev/null > $dir/out/$tag.log 2>&1
echo "exit=$? runtime=$(( $(date +%s)-start ))s" >> $dir/out/$tag.log
