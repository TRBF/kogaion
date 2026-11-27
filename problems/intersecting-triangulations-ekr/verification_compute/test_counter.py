"""Brute-force test of make_cnf.sinz_atmost: for all small m, R and every assignment of the z's, the clauses are
satisfiable by some assignment of the auxiliaries iff (#true z) <= R."""
import itertools
from make_cnf import sinz_atmost
for m in range(1, 5):
    for R in range(-1, min(m, 3)+1):
        cls = []; nv = sinz_atmost(list(range(1, m+1)), R, m, cls)
        aux = list(range(m+1, nv+1))
        for zs in itertools.product([0, 1], repeat=m):
            ok = False
            for av in itertools.product([0, 1], repeat=len(aux)):
                val = dict(zip(range(1, m+1), zs)); val.update(zip(aux, av))
                if all(any((val[abs(l)] == 1) == (l > 0) for l in c) for c in cls): ok = True; break
            assert ok == (sum(zs) <= R), (m, R, zs)
print("sinz_atmost: exhaustive test passed for m<=4, -1<=R<=min(m,3)")
