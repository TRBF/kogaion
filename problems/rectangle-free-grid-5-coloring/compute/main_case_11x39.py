#!/usr/bin/env python3
"""11x39 MAIN-CASE ansatz (not exhaustive): every column has type (3,2,2,2,2) and colour k is the triple in
t_k columns with t = (8,8,8,8,7)  <=>  colour k has exactly 78+t_k cells.  Row/column lex SB only."""
import subprocess, sys
from pysat.formula import CNF
from pysat.card import CardEnc, EncType
subprocess.run([sys.executable, 'gen_cnf_rc.py', '11', '39', '--sbrc', '--out', '/tmp/mc.cnf'], check=True)
f = CNF(from_file='/tmp/mc.cnf'); top = f.nv; n, m, C = 11, 39, 5
x = lambda i, j, k: 1 + (i*m + j)*C + k
for j in range(m):
    for k in range(C):
        lits = [x(i, j, k) for i in range(n)]
        e = CardEnc.atleast(lits, 2, top_id=top, encoding=EncType.seqcounter); f.extend(e.clauses); top = max(top, e.nv)
        e = CardEnc.atmost(lits, 3, top_id=top, encoding=EncType.seqcounter); f.extend(e.clauses); top = max(top, e.nv)
for k, t in enumerate([8, 8, 8, 8, 7]):
    lits = [x(i, j, k) for i in range(n) for j in range(m)]
    e = CardEnc.equals(lits, 78 + t, top_id=top, encoding=EncType.totalizer); f.extend(e.clauses); top = max(top, e.nv)
f.to_file(sys.argv[1]); print('written', top, len(f.clauses))
