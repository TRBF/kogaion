#!/usr/bin/env python3
"""(variant: --sbrc = only row/column lex constraints, valid without colour symmetry)
Generate DIMACS CNF for: n x m grid, c colours, no monochromatic rectangle.
Variables x(i,j,k) = cell (i,j) has colour k.  Exactly-one per cell.
Symmetry breaking (optional, --sb): lex-leader of the orbit under
S_rows x S_cols x S_colours, reading one-hot vectors row-major:
  * rows lex-nonincreasing (adjacent rows, one-hot row vectors)
  * columns lex-nonincreasing (adjacent columns, one-hot column vectors, top-down)
  * row 0 colours nondecreasing along columns  (implied by col-lex + colour relabel)
  * colour 0..c-1 counts in row 0 nonincreasing is NOT encoded (kept simple)
All of these hold for the lex-max element of any orbit, so SB preserves satisfiability.
Optional --maxblock s: every column/row colour block has size <= s (only when proven valid!).
"""
import sys, argparse, itertools
p = argparse.ArgumentParser()
p.add_argument('n', type=int); p.add_argument('m', type=int)
p.add_argument('--c', type=int, default=5)
p.add_argument("--sb", action="store_true"); p.add_argument("--sbrc", action="store_true")
p.add_argument('--out', default='-')
a = p.parse_args()
n, m, C = a.n, a.m, a.c
nv = 0
def x(i, j, k): return 1 + (i*m + j)*C + k
nv = n*m*C
cls = []
for i in range(n):
    for j in range(m):
        cls.append([x(i,j,k) for k in range(C)])
        for k1 in range(C):
            for k2 in range(k1+1, C):
                cls.append([-x(i,j,k1), -x(i,j,k2)])
for k in range(C):
    for i1, i2 in itertools.combinations(range(n), 2):
        for j1, j2 in itertools.combinations(range(m), 2):
            cls.append([-x(i1,j1,k), -x(i1,j2,k), -x(i2,j1,k), -x(i2,j2,k)])
def newv():
    global nv
    nv += 1; return nv
def lex_ge(A, B):
    """A >=lex B for equal-length lists of literals."""
    e_prev = None  # None means 'true'
    for t, (at, bt) in enumerate(zip(A, B)):
        pre = [] if e_prev is None else [-e_prev]
        cls.append(pre + [at, -bt])           # prefix equal -> a_t >= b_t
        if t == len(A) - 1: break
        e = newv()
        # prefix equal and a_t == b_t -> e ; (a_t>=b_t already) so a_t==b_t <=> a_t | ~b_t ... encode both cases
        cls.append(pre + [-at, -bt, e])        # both 1
        cls.append(pre + [at, bt, e])          # both 0
        e_prev = e
if a.sb or a.sbrc:
    rowvec = lambda i: [x(i,j,k) for j in range(m) for k in range(C)]
    colvec = lambda j: [x(i,j,k) for i in range(n) for k in range(C)]
    for i in range(n-1): lex_ge(rowvec(i), rowvec(i+1))
    for j in range(m-1): lex_ge(colvec(j), colvec(j+1))
    if a.sbrc: pass
    else: cls.append([x(0,0,0)])
    for j in (range(m-1) if not a.sbrc else []):
        for k in range(C):
            # x(0,j,k) -> colour of (0,j+1) >= k
            cls.append([-x(0,j,k)] + [x(0,j+1,kk) for kk in range(k, C)])
    # first column colours: by colour relabel, first occurrence order in reading is 0,1,2,...:
    # (captured by lex; omitted)
f = sys.stdout if a.out == '-' else open(a.out, 'w')
f.write(f"p cnf {nv} {len(cls)}\n")
f.write(''.join(' '.join(map(str, c)) + ' 0\n' for c in cls))
