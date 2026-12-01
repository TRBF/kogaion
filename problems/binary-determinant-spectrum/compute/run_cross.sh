#!/bin/sh
# Cross-validation of the symmetry breaking at T=739 (run from compute/), sequential (1 process):
#  (i) KEYALT build: different entry order in the lex-max conditions, alternating patterns, a=0..6
#  (ii) default build with block patterns O^(12-a) E^a, a=1..6
cc -O3 -DKEYALT -o gram_keyalt src/gram.c -lm
for a in 0 1 2 3 4 5 6; do p=$(./pat.sh 12 $a); ./gram_keyalt 12 739 $p 0 1 0 out/keyalt/t12_739_$p.txt; done
for a in 1 2 3 4 5 6; do p=$(./pat2.sh 12 $a); ./gram 12 739 $p 0 1 0 out/pat2/t12_739_$p.txt; done
