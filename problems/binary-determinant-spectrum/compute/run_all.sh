#!/bin/sh
# Full pipeline for threshold T (default 739), from the compute/ directory:
#   sh run_all.sh [T]
# Wall clock on Apple M2 (6 parallel processes): ~4 min Gram enumeration + ~1 min frame
# decomposition + ~40 min SAT cross-check (optional, last step).
set -e
T=${1:-739}
PY=../../../.venv/bin/python
cc -O3 -o gram src/gram.c -lm
cc -O3 -o decomp src/decomp.c
mkdir -p out logs out/dec$T
# 1. Gram candidates, one process per class pattern a = 0..6 (a = size of smaller parity class)
for a in 0 1 2 3 4 5 6; do p=$(./pat.sh 12 $a); ./gram 12 $T $p 0 1 0 out/t12_${T}_$p.txt & done; wait
# 2. exact re-check + tally; writes out/t12_$T.{conj,nonconj}.txt and summary json
$PY analyze.py 12 $T out/t12_$T out/t12_${T}_*.txt
# 3. exhaustive frame decomposition of every candidate whose value is NOT in the conjectured list
( cd out/dec$T && rm -f chunk_* && awk '{print > sprintf("chunk_%02d", (NR-1)%6)}' ../t12_$T.nonconj.txt )
for c in out/dec$T/chunk_??; do ./decomp 12 $c $c.dec & done; wait
cat out/dec$T/chunk_??.dec | awk '{print $3}' | sort | uniq -c
# 4. (independent) SAT decomposition check of the same candidates
mkdir -p out/sat$T
( cd out/sat$T && rm -f chunk_* && awk '{print > sprintf("chunk_%d", (NR-1)%5)}' ../t12_$T.nonconj.txt )
for i in 0 1 2 3 4; do $PY sat_decomp.py 12 out/sat$T/chunk_$i out/sat$T/chunk_$i.sat & done; wait
cat out/sat$T/chunk_?.sat | awk '{print $3}' | sort | uniq -c
