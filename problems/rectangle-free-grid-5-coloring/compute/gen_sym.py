#!/usr/bin/env python3
"""CNF for rectangle-free C-colouring of n x m grid, with an imposed automorphism g
(acting simultaneously on rows, columns, colours):  colour(g(i), g(j)) = g(colour(i,j)).
Row action / column action given as lists of cycle lengths (cycles on consecutive indices,
remaining indices fixed); colour action given as a permutation list.
Imposing a symmetry only restricts the search: a SAT answer is a genuine colouring,
an UNSAT answer only says 'no colouring with this symmetry'.
usage: gen_sym.py n m --rows 11,11 --cols 11,11,11 --colperm 0,1,2,3,4 [--seed-fix] --out f.cnf
"""
import argparse, itertools
p = argparse.ArgumentParser()
p.add_argument('n', type=int); p.add_argument('m', type=int)
p.add_argument('--c', type=int, default=5)
p.add_argument('--rows', default=''); p.add_argument('--cols', default='')
p.add_argument('--colperm', default='')
p.add_argument('--rowshift', default='', help='optional explicit cycle steps e.g. 1 or 2 (power of the cycle) per orbit')
p.add_argument('--out', required=True)
a = p.parse_args()
n, m, C = a.n, a.m, a.c
def perm_from_cycles(N, spec):
    P = list(range(N)); pos = 0
    if spec:
        for L in map(int, spec.split(',')):
            for t in range(L): P[pos+t] = pos + (t+1) % L
            pos += L
    assert pos <= N
    return P
R = perm_from_cycles(n, a.rows); Cc = perm_from_cycles(m, a.cols)
K = list(map(int, a.colperm.split(','))) if a.colperm else list(range(C))
def x(i, j, k): return 1 + (i*m + j)*C + k
cls = []
for i in range(n):
    for j in range(m):
        cls.append([x(i,j,k) for k in range(C)])
        for k1, k2 in itertools.combinations(range(C), 2):
            cls.append([-x(i,j,k1), -x(i,j,k2)])
        for k in range(C):
            cls.append([-x(i,j,k), x(R[i], Cc[j], K[k])])
            cls.append([x(i,j,k), -x(R[i], Cc[j], K[k])])
for k in range(C):
    for i1, i2 in itertools.combinations(range(n), 2):
        for j1, j2 in itertools.combinations(range(m), 2):
            cls.append([-x(i1,j1,k), -x(i1,j2,k), -x(i2,j1,k), -x(i2,j2,k)])
with open(a.out, 'w') as f:
    f.write(f"p cnf {n*m*C} {len(cls)}\n")
    f.write(''.join(' '.join(map(str, c)) + ' 0\n' for c in cls))
