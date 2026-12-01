#!/bin/sh
for grp in "6 3 0" "5 4" "2 1"; do
  ( for a in $grp; do ./genum2min 12 816 $a 0 1 0 out/c816_a$a.nc 0 conj_no816.txt /dev/null 2>/dev/null; done ) &
done
wait
cat out/c816_a*.nc | awk '$1==816' > out/c816.nc
