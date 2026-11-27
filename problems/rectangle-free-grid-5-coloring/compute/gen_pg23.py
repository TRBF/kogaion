#!/usr/bin/env python3
"""Ansatz for 11 x 39: rows = PG(2,3) minus two points P,Q.  Monochromatic triples inside a column must be
collinear in PG(2,3); per column each colour used 1..3 times (forces type (3,2,2,2,2) as 11=3+2+2+2+2 max).
A SAT answer is a genuine colouring (verified separately); UNSAT only kills the ansatz."""
import itertools, sys
from pysat.card import CardEnc, EncType
F = 3
pts = []
for v in itertools.product(range(F), repeat=3):
    if any(v):
        f = next(t for t in v if t); inv = pow(f, -1, F)
        w = tuple((t*inv) % F for t in v)
        if w not in pts: pts.append(w)
assert len(pts) == 13
lines = [[p for p in pts if sum(a*b for a, b in zip(L, p)) % F == 0] for L in pts]
P, Q = pts[0], pts[1]
rows = [p for p in pts if p not in (P, Q)]
col3 = {frozenset(t) for L in lines for t in itertools.combinations([rows.index(p) for p in L if p in rows], 3)}
print('collinear row-triples', len(col3), file=sys.stderr)
n, m, C = 11, int(sys.argv[1]) if len(sys.argv) > 1 else 39, 5
def x(i, j, k): return 1 + (i*m + j)*C + k
cls = []; nv = n*m*C
for i in range(n):
    for j in range(m):
        cls.append([x(i,j,k) for k in range(C)])
        for k1, k2 in itertools.combinations(range(C), 2): cls.append([-x(i,j,k1), -x(i,j,k2)])
for k in range(C):
    for i1, i2 in itertools.combinations(range(n), 2):
        for j1, j2 in itertools.combinations(range(m), 2):
            cls.append([-x(i1,j1,k), -x(i1,j2,k), -x(i2,j1,k), -x(i2,j2,k)])
    for j in range(m):
        for t in itertools.combinations(range(n), 3):
            if frozenset(t) not in col3: cls.append([-x(i,j,k) for i in t])
        lits = [x(i,j,k) for i in range(n)]; cls.append(lits)
for j in range(m): cls.append([x(0,j,0)]) if False else None
# symmetry: colour of row 0 in column j sorted (column permutation + colour relabel): row0 nondecreasing
for j in range(m-1):
    for k in range(C): cls.append([-x(0,j,k)] + [x(0,j+1,kk) for kk in range(k, C)])
cls.append([x(0,0,0)])
out = sys.argv[2] if len(sys.argv) > 2 else 'cnf/pg23_11x39.cnf'
with open(out, 'w') as f:
    f.write(f"p cnf {nv} {len(cls)}\n"); f.write(''.join(' '.join(map(str, c)) + ' 0\n' for c in cls))
