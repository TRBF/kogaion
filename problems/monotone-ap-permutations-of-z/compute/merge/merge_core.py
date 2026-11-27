"""Minimal set of mixed 4-APs that already rules out every interleaving of
Ho[:K] (nonnegatives) with its mirror (x->-x or x->-1-x).  Deletion-based MUS over APs."""
import sys, itertools
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from ho import ho_list
from pysat.solvers import Solver
K = int(sys.argv[1]); mirror = sys.argv[2]
H = ho_list(min_len=K)[:K]
P = H; Q = [-1 - x for x in H] if mirror == 'm1' else [-x for x in H if x != 0]
A, Bn = len(P), len(Q)
posP = {v: i for i, v in enumerate(P)}; posQ = {v: j for j, v in enumerate(Q)}
var = lambda i, j: i * Bn + j + 1
TRUE = A * Bn + 1
base = [[TRUE]]
for i in range(A):
    for j in range(Bn):
        if j + 1 < Bn: base.append([-var(i, j), var(i, j + 1)])
        if i + 1 < A: base.append([-var(i + 1, j), var(i, j)])
def before(x, y):
    if x in posP and y in posP: return TRUE if posP[x] < posP[y] else -TRUE
    if x in posQ and y in posQ: return TRUE if posQ[x] < posQ[y] else -TRUE
    if x in posP: return var(posP[x], posQ[y])
    return -var(posP[y], posQ[x])
V = set(P) | set(Q); vals = sorted(V)
aps = []
for a in vals:
    for d in range(1, (vals[-1] - a) // 3 + 1):
        t = [a + k * d for k in range(4)]
        if all(x in V for x in t) and not (all(x >= 0 for x in t) or all(x < 0 for x in t)):
            aps.append(t)
def unsat(sub):
    s = Solver(name='cadical195', bootstrap_with=base)
    for t in sub:
        fw = [before(t[k], t[k + 1]) for k in range(3)]
        s.add_clause([-l for l in fw]); s.add_clause(fw)
    r = not s.solve(); s.delete(); return r
assert unsat(aps)
core = list(aps)
i = 0
while i < len(core):
    trial = core[:i] + core[i + 1:]
    if unsat(trial): core = trial
    else: i += 1
print(f"P={P}\nQ={Q}\nminimal core ({len(core)} APs):")
for t in core:
    fwd = [(before(t[k], t[k+1])) for k in range(3)]
    print("  ", t)
