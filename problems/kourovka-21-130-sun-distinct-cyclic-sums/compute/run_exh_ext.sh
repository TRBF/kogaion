#!/bin/bash
# Exhaustive (up to affine symmetry) for Z_37, Z_39 (= Z_3 x Z_13), Z_41
export OMP_NUM_THREADS=10
for n in 37 39 41; do timeout 5400 ./sun exh2 $n > exh_Z$n.out 2>&1; done
