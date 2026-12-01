#!/bin/sh
# positive-control sampling over all a at threshold T (3 processes)
T=$1; K=$2; S=$3
for grp in "6 3 0" "5 4" "2 1"; do
  ( for a in $grp; do sh sample_all.sh $T $a $K $S; done ) &
done
wait
cat out/sample_T${T}_a*.nc > out/sample$T.nc
