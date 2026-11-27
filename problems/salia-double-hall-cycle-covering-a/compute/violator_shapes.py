"""For each isomorphism type of linear forest F in K_n (and the Ham cycle), decide by ILP whether there is a
dHp instance (multiplicities 0..n) in which F is a MINIMAL Hall violator: sum_{T(F)} mult <= |F|-1 and
sum_{T(F')} mult >= |F'| for all proper F' <F with |F'|>=1.  Usage: python violator_shapes.py n"""
import sys, itertools, numpy as np
from scipy.optimize import milp, LinearConstraint, Bounds
n = int(sys.argv[1])
pc = lambda x: bin(x).count('1')
types = [t for t in range(1 << n) if pc(t) >= 2]; NT = len(types)
rows = [[1.0 if pc(t & S) >= 2 else 0.0 for t in types] for S in range(1 << n) if pc(S) >= 2]
lbs = [pc(S) for S in range(1 << n) if pc(S) >= 2]
def tf(F): return [1.0 if any((t & e) == e for e in F) else 0.0 for t in types]
def rec(rem, mx):
    yield ()
    for k in range(min(mx, rem - 1), 0, -1):
        for rest in rec(rem - k - 1, k): yield (k,) + rest
shapes = []
for p in rec(n, n):
    if sum(p) < 3: continue
    F = []; v = 0
    for k in p:
        F += [(1 << (v + i)) | (1 << (v + i + 1)) for i in range(k)]; v += k + 1
    shapes.append((str(p), F))
shapes.append(('HamCycle', [(1 << i) | (1 << ((i + 1) % n)) for i in range(n)]))
for name, F in shapes:
    A = list(rows); lo = list(lbs); hi = [np.inf] * len(rows)
    A.append(tf(F)); lo.append(-np.inf); hi.append(len(F) - 1)
    for k in range(1, len(F)):
        for Fp in itertools.combinations(F, k):
            A.append(tf(Fp)); lo.append(k); hi.append(np.inf)
    r = milp(np.ones(NT), constraints=LinearConstraint(np.array(A), lo, hi), integrality=np.ones(NT), bounds=Bounds(0, n))
    if r.status == 0:
        x = np.round(r.x).astype(int)
        inst = {''.join(str(i) for i in range(n) if types[j] >> i & 1): int(x[j]) for j in range(NT) if x[j]}
        print(n, name, '|F|=', len(F), 'FEASIBLE min|B|=', int(sum(x)), inst, flush=True)
    else:
        print(n, name, '|F|=', len(F), 'infeasible', flush=True)
