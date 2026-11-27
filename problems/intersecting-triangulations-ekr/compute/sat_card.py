"""Write CNF: intersecting family of size >= K exists (K = C_{N-3}+1 => UNSAT expected). Pair clauses + totalizer."""
import sys, time
from pysat.formula import CNF
from pysat.card import CardEnc, EncType
from rc2_check import triangulations_by_flips
N = int(sys.argv[1]); K = int(sys.argv[2]); out = sys.argv[3]
enc = {"tot": EncType.totalizer, "seq": EncType.seqcounter, "mtot": EncType.mtotalizer, "kmtot": EncType.kmtotalizer, "sn": EncType.sortnetwrk, "card": EncType.cardnetwrk}[sys.argv[4] if len(sys.argv) > 4 else "card"]
T = [frozenset(t) for t in triangulations_by_flips(N)]; n = len(T)
cnf = CNF()
for i in range(n):
    for j in range(i+1, n):
        if not (T[i] & T[j]): cnf.append([-(i+1), -(j+1)])
c = CardEnc.atleast(lits=list(range(1, n+1)), bound=K, top_id=n, encoding=enc)
cnf.extend(c.clauses); cnf.to_file(out); print("vars", c.nv, "clauses", len(cnf.clauses))
