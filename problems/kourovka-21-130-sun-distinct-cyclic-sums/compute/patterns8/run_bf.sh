#!/bin/bash
# brute force over actual groups, then lookup in the orbit lists. Run from this directory.
jobs8="9 11 13 15 17 19 21 23 25 27 3_9 5_5 3_3_3 3_7"
jobs9="9 11 13 15 17 19 21 23 3_9 5_5 3_3_3 3_7"
( for g in $jobs8; do echo "8 $g"; done; for g in $jobs9; do echo "9 $g"; done ) | \
  xargs -P 12 -L 1 bash -c 'k=$0; g=$1; timeout 3h ./bf $k ${g//_/ } > bfout/k${k}_$g.txt 2> bfout/k${k}_$g.err'
for f in bfout/k8_*.txt; do ./enum 8 out_n8 1 lookup $f 2>/dev/null; done
for f in bfout/k9_*.txt; do ./enum 9 out_n9 1 lookup $f 2>/dev/null; done
cat bfout/k8_*.err bfout/k9_*.err
