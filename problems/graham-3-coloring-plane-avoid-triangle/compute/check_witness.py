"""INDEPENDENT checker for witness2_*.json (2-colour certificates in Q(sqrt-3)).
Different code path from exact_verify.py:
  * each triple {p,q,r} is checked to be a congruent copy of T=(0,1,z) by searching
    a vertex correspondence and checking r-p == (q-p)*w exactly for w in {z, conj z},
    with |q-p|^2 == 1 (orientation/affine test, not SSS);
  * 2-colourability decided with a different CNF encoding (one Boolean per point,
    NAE clauses) by MiniSat 2.2 and Lingeling.
usage: check_witness.py witness.json zx zy      (z = zx + zy*sqrt(-3))"""
import sys, json, itertools
from fractions import Fraction as F
from pysat.solvers import Solver
D = 3
def mul(a, b): return (a[0]*b[0] - D*a[1]*b[1], a[0]*b[1] + a[1]*b[0])
def sub(a, b): return (a[0]-b[0], a[1]-b[1])
def nrm(a): return a[0]*a[0] + D*a[1]*a[1]
W = json.load(open(sys.argv[1]))
z = (F(sys.argv[2]), F(sys.argv[3])); zb = (z[0], -z[1])
P = [(F(x), F(y)) for x, y in W['points']]
def is_copy(t):
    for a, b, c in itertools.permutations(t):
        u = sub(P[b], P[a])
        if nrm(u) != 1: continue
        for w in (z, zb):
            if sub(P[c], P[a]) == mul(u, w):
                return True
    return False
T = W['triples']
assert len(set(map(tuple, map(sorted, T)))) == len(T)
bad = [t for t in T if not is_copy(t)]
print('points', len(P), 'distinct', len(set(P)), 'triples', len(T), 'non-copies', len(bad))
# merge exact duplicates (identifying vertices only adds constraints, so a merged
# UNSAT instance is at least as strong; we check the merged instance)
canon = {}
rep = [canon.setdefault(p, i) for i, p in enumerate(P)]
T = [[rep[v] for v in t] for t in T]
print('after merging duplicates: distinct triples', len(set(tuple(sorted(t)) for t in T)))
cls = []
for a, b, c in T:
    cls.append([a+1, b+1, c+1]); cls.append([-(a+1), -(b+1), -(c+1)])
for name in ('minisat22', 'lingeling'):
    s = Solver(name=name, bootstrap_with=cls); print(name, 'SAT' if s.solve() else 'UNSAT'); s.delete()
