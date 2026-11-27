#!/bin/bash
cd /data/code/conjecturesgobrr/problems/barat-non-nested-matching-ordered-ramsey/compute/prop
k=$1; [ -e cubes8/res_cube$k.txt ] && exit 0
timeout ${TL:-5400} ./nnprop 8 23 cubes8/log_cube$k.txt 1 cubes8/cube$k.cnf > cubes8/res_cube$k.txt 2>&1
