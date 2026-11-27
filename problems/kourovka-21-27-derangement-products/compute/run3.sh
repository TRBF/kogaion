#!/bin/bash
# usage: bash run3.sh tag 'ClassicalRun("S",4,7,"S4(7)",out,fail); ...'
dir=/data/code/conjecturesgobrr/problems/kourovka-21-27-derangement-products/compute
tag=$1
cat > $dir/out/$tag.g <<EOG
Read("$dir/classical.g"); Read("$dir/minusfix.g");
out := OutputTextFile("$dir/out/$tag.txt", false);
SetPrintFormattingStatus(out, false);
$2
AppendTo(out, "DONE\n");
CloseStream(out);
QUIT;
EOG
s=$(date +%s)
timeout ${TMO:-7200} /data/code/conjecturesgobrr/tools/gap.sh -o ${MEM:-900m} $dir/out/$tag.g < /dev/null > $dir/out/$tag.log 2>&1
echo "exit=$? runtime=$(( $(date +%s)-s ))s" >> $dir/out/$tag.log
