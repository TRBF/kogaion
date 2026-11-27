#!/bin/bash
cd $(dirname $0)
run(){ n=$1; p=$2; k=$3; K=$4; f=levelfree_n${n}_p${p}_s${k}of${K}
  setsid nohup bash -c "s=\$(date +%s); PROGRESS=1 timeout 4200 ./levelfree $n $p $k $K > $f.out 2> $f.err; echo \"exit=\$? wall=\$(( \$(date +%s)-s ))s\" >> $f.out" >/dev/null 2>&1 < /dev/null & }
run 195 3 0 3; run 195 3 1 3; run 195 3 2 3
run 195 5 0 2; run 195 5 1 2
run 195 13 0 2; run 195 13 1 2
