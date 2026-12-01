#!/bin/sh
# (1) check-mode (exact assertions) production run, a=1 and a=2, T=739
# (2) max-greedy ordering (other symmetry breaking) at T=800 for a=1..6, compare invariant classes
TO=1500
( for a in 1 2; do perl -e 'alarm shift; exec @ARGV' 3000 ./genum2min 12 739 $a 0 1 0 /dev/null 1 conj_n12.txt out/chk739_a$a.inv; echo "exit $?"; done > logs/chk739.log 2>&1 ) &
( for a in 1 3 5; do perl -e 'alarm shift; exec @ARGV' $TO ./genum2 12 800 $a 0 1 0 out/x800_a$a.nc 0 conj_n12.txt out/x800_a$a.inv; echo "exit $?"; done > logs/x800_135.log 2>&1 ) &
( for a in 2 4 6; do perl -e 'alarm shift; exec @ARGV' $TO ./genum2 12 800 $a 0 1 0 out/x800_a$a.nc 0 conj_n12.txt out/x800_a$a.inv; echo "exit $?"; done > logs/x800_246.log 2>&1 ) &
wait
