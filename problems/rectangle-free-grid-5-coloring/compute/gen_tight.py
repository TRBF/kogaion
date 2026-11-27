#!/usr/bin/env python3
"""'Tight' CNF for 5-colouring the n x m grid without monochromatic rectangles, for cells near the
pair-counting bound.  Variables: x(i,j,k) cell colours (exactly one); y(k,p,j) <-> x(i,j,k)&x(i',j,k) for
row pair p={i,i'}.  Rectangle-freeness == AMO_j y(k,p,j) for every (k,p).
Implied (by Lemma, see report) constraint: with D = 5*C(n,2) - m*mu(n) (mu(n)= min over 5-part splits of n
of sum C(a,2)), at most D of the 5*C(n,2) slots (k,p) are unused:  ALO_j y(k,p,j) OR d(k,p),  sum d <= D.
Proof of lemma: sum_j sum_k C(a_jk,2) = #used slots <= 5C(n,2) and each column contributes >= mu(n).
Optional --sb adds the same lex-leader symmetry breaking as gen_cnf.py."""
import argparse, itertools
from math import comb
from pysat.card import CardEnc, EncType
p = argparse.ArgumentParser(); p.add_argument('n', type=int); p.add_argument('m', type=int)
p.add_argument('--sb', action='store_true'); p.add_argument('--out', required=True)
a = p.parse_args(); n, m, C = a.n, a.m, 5
q, r = divmod(n, C); mu = r*comb(q+1, 2) + (C-r)*comb(q, 2)
D = C*comb(n, 2) - m*mu; assert D >= 0, "counting already excludes"
nv = n*m*C
def x(i, j, k): return 1 + (i*m + j)*C + k
def newv():
    global nv; nv += 1; return nv
cls = []
for i in range(n):
    for j in range(m):
        cls.append([x(i,j,k) for k in range(C)])
        for k1, k2 in itertools.combinations(range(C), 2): cls.append([-x(i,j,k1), -x(i,j,k2)])
dvars = []
for k in range(C):
    for i1, i2 in itertools.combinations(range(n), 2):
        ys = []
        for j in range(m):
            y = newv(); ys.append(y)
            cls += [[-y, x(i1,j,k)], [-y, x(i2,j,k)], [y, -x(i1,j,k), -x(i2,j,k)]]
        for y1, y2 in itertools.combinations(ys, 2): cls.append([-y1, -y2])
        d = newv(); dvars.append(d); cls.append(ys + [d])
enc = CardEnc.atmost(dvars, bound=D, top_id=nv, encoding=EncType.seqcounter) if D < len(dvars) else None
if enc: cls += enc.clauses; nv = max(nv, enc.nv)
def lex_ge(A, B):
    e_prev = None
    for t, (at, bt) in enumerate(zip(A, B)):
        pre = [] if e_prev is None else [-e_prev]
        cls.append(pre + [at, -bt])
        if t == len(A) - 1: break
        e = newv(); cls.append(pre + [-at, -bt, e]); cls.append(pre + [at, bt, e]); e_prev = e
if a.sb:
    for i in range(n-1): lex_ge([x(i,j,k) for j in range(m) for k in range(C)], [x(i+1,j,k) for j in range(m) for k in range(C)])
    for j in range(m-1): lex_ge([x(i,j,k) for i in range(n) for k in range(C)], [x(i,j+1,k) for i in range(n) for k in range(C)])
    cls.append([x(0,0,0)])
    for j in range(m-1):
        for k in range(C): cls.append([-x(0,j,k)] + [x(0,j+1,kk) for kk in range(k, C)])
with open(a.out, 'w') as f:
    f.write(f"p cnf {nv} {len(cls)}\n"); f.write(''.join(' '.join(map(str, c)) + ' 0\n' for c in cls))
print('D =', D, 'vars', nv, 'clauses', len(cls))
