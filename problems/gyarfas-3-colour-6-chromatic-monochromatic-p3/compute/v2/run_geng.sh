#!/bin/bash
# usage: run_geng.sh n emin emax mod nworkers
# Exhaustive: all connected graphs on n vertices, min degree >=5, emin<=|E|<=emax (geng, iso-free),
# filtered by colfilt (keep non-5-colourable; K6-containing graphs are kept too: no 'k6' flag).
set -e
cd "$(dirname "$0")"
G=../../../../tools/nauty2_8_9/geng
n=$1; lo=$2; hi=$3; mod=$4; P=$5
mkdir -p out/p$n
seq 0 $((mod-1)) | xargs -P $P -I{} sh -c "$G -q -c -d5 $n $lo:$hi {}/$mod | ./colfilt > out/p$n/c_{}.g6 2> out/p$n/c_{}.log"
cat out/p$n/c_*.g6 > out/chi6_n$n.g6
awk '{r+=$2; c+=$4} END {print "n='$n' read",r,"non-5-colourable",c}' out/p$n/c_*.log | tee out/summary_n$n.txt
