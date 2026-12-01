#!/bin/sh
# Regenerate all candidates (incl. conjectured values) for one a at T, keep <=K random per value.
T=$1; a=$2; K=$3; S=$4
./genum2min 12 $T $a 0 1 0 $S/all_a$a.nc 0 empty.txt /dev/null 2>/dev/null
awk -v K=$K 'BEGIN{srand(7)} {v=$1; c[v]++; if (c[v]<=K) print; else if (rand() < 0.002 && extra[v]++ < K) print}' $S/all_a$a.nc > out/sample_T${T}_a$a.nc
rm -f $S/all_a$a.nc
