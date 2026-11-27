#!/bin/bash
# Cross-check exact CRT coefficients (n=11,12 pinned certificates) against the independent
# GF(p^2)/F_p table-based implementation coeffgf, for several small primes p.
check(){ n=$1; c=$2; shift 2; for p in 13 17 19 23; do ( v=$(./coeffgf cyc0 $n $p "$@"); e=$(python3 -c "print(($c)%$p)"); echo "n=$n t=($*) p=$p gf=$v exact_mod=$e $([ "$v" = "$e" ] && echo OK || echo MISMATCH)" ) & done; wait; }
check 11 -11098103614834 9 9 9 9 9 9 9 9 9 8
check 11 -57741547347212 9 9 9 9 9 8 9 9 9 9
check 12 -2675124111304469 10 10 10 10 10 10 10 10 10 10 9
check 12 -381117960294483071 10 10 10 10 10 10 10 10 9 10 10
