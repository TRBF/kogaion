#!/usr/bin/env python3
"""Case instances for 11 x m (column-type case split).  Usage:
  case_11.py m "t0,t1,t2,t3,t4" "special column count-vectors" out.cnf
Columns 0..m-s-1 (s = #special columns) are forced to type (3,2,2,2,2) (each colour 2..3 cells);
special column c (last s columns) has colour counts EXACTLY the given vector (e.g. 3,3,2,2,1).
Colour k has exactly  2*(m-s) + t_k + sum_special counts_k  cells, where t_k = #normal columns in which k is
the triple (sum t_k = m-s).  Symmetry breaking: row lex only (valid under row permutations).
"""
import subprocess, sys, itertools
from pysat.formula import CNF
from pysat.card import CardEnc, EncType
m = int(sys.argv[1]); t = list(map(int, sys.argv[2].split(',')))
specs = [list(map(int, v.split(','))) for v in sys.argv[3].split(';')] if sys.argv[3] else []
out = sys.argv[4]; n, C = 11, 5; s = len(specs); assert sum(t) == m - s
P = sys.executable
subprocess.run([P, 'gen_cnf_rc.py', '11', str(m), '--out', '/tmp/case_base.cnf'], check=True)
f = CNF(from_file='/tmp/case_base.cnf'); top = f.nv
x = lambda i, j, k: 1 + (i*m + j)*C + k
def add(e):
    global top; f.extend(e.clauses); top = max(top, e.nv)
for j in range(m):
    for k in range(C):
        lits = [x(i, j, k) for i in range(n)]
        if j < m - s:
            add(CardEnc.atleast(lits, 2, top_id=top, encoding=EncType.seqcounter)); add(CardEnc.atmost(lits, 3, top_id=top, encoding=EncType.seqcounter))
        else:
            add(CardEnc.equals(lits, specs[j-(m-s)][k], top_id=top, encoding=EncType.seqcounter))
for k in range(C):
    lits = [x(i, j, k) for i in range(n) for j in range(m)]
    add(CardEnc.equals(lits, 2*(m-s) + t[k] + sum(v[k] for v in specs), top_id=top, encoding=EncType.totalizer))
# row lex (rows interchangeable)
def lex_ge(A, B):
    global top
    e_prev = None
    for q, (at, bt) in enumerate(zip(A, B)):
        pre = [] if e_prev is None else [-e_prev]
        f.append(pre + [at, -bt])
        if q == len(A) - 1: break
        top += 1; e = top; f.append(pre + [-at, -bt, e]); f.append(pre + [at, bt, e]); e_prev = e
for i in range(n-1): lex_ge([x(i,j,k) for j in range(m) for k in range(C)], [x(i+1,j,k) for j in range(m) for k in range(C)])
f.to_file(out)
