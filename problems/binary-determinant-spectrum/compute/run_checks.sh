#!/bin/sh
# Validation runs (see report.md).  Run from compute/.
# A: arithmetic self-check build (every completed column's det recomputed by full Bareiss) at T=800
for a in 0 1 2 3 4 5 6; do p=$(./pat.sh 12 $a); ./to.sh 3000 ./gram_chk 12 800 $p 0 1 0 out/chk/t12_800_$p.txt & done; wait
# B: no-lex build (only switching normalization) at T=1000, compare with lex build
for a in 0 1 2 3 4 5 6; do p=$(./pat.sh 12 $a); ./to.sh 3000 ./gram_nolex 12 1000 $p 0 1 0 out/nolex/t12_1000_$p.txt & done; wait
