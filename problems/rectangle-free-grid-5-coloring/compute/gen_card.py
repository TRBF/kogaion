#!/usr/bin/env python3
"""gen_cnf.py output + extra (proven-valid, see report) cardinality constraints:
   every column contains each colour between lo and hi times (sequential counter encodings via pysat).
usage: gen_card.py in.cnf n m lo hi out.cnf
"""
import sys
from pysat.formula import CNF
from pysat.card import CardEnc, EncType
inp, n, m, lo, hi, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), sys.argv[6]
C = 5
f = CNF(from_file=inp); top = f.nv
def x(i, j, k): return 1 + (i*m + j)*C + k
for j in range(m):
    for k in range(C):
        lits = [x(i, j, k) for i in range(n)]
        encs = [CardEnc.atmost(lits, bound=hi, top_id=top, encoding=EncType.seqcounter)]
        if lo > 1: encs.append(CardEnc.atleast(lits, bound=lo, top_id=top, encoding=EncType.seqcounter))
        if lo == 1: f.append(lits)
        for enc in encs:
            f.extend(enc.clauses); top = max(top, enc.nv)
f.to_file(out)
