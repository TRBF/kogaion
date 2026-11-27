"""Test whether the subgraph H_t of KG_s(n,k) (sets whose cyclic gap-excess vector (g_i - s) has at most t nonzero
entries) already has no c-colouring, c = n-sk+s-1. SAT via pysat Cadical195, clique fixing + no other SB.
usage: subtest.py s k n t [timeout]"""
import sys, time, itertools
from pysat.solvers import Cadical195
from kg import build
from encode import find_clique

def nz(K, n, s):
    K = sorted(K); return sum(1 for i in range(len(K)) if (K[(i+1) % len(K)] - K[i]) % n != s)

s, k, n, t = map(int, sys.argv[1:5])
c = n - s*k + s - 1
V, masks, E, adj = build(n, k, s, check=False)
keep = [v for v in range(len(V)) if nz(V[v], n, s) <= t]
idx = {v: i for i, v in enumerate(keep)}
Vs = [V[v] for v in keep]; ms = [masks[v] for v in keep]
Q = find_clique(Vs, ms, n, k)[:c]
var = lambda v, j: v*c + j + 1
S = Cadical195()
for v in range(len(Vs)): S.add_clause([var(v, j) for j in range(c)])
ne = 0
for a in range(len(Vs)):
    for b in range(a+1, len(Vs)):
        if ms[a] & ms[b] == 0:
            ne += 1
            for j in range(c): S.add_clause([-var(a, j), -var(b, j)])
for j, v in enumerate(Q): S.add_clause([var(v, j)])
t0 = time.time()
r = S.solve()
print(f"s={s} k={k} n={n} t={t} c={c} |H|={len(Vs)} of {len(V)} edges={ne} clique={len(Q)} -> {'SAT (H is c-colourable)' if r else 'UNSAT (chi(H)>c)'} {time.time()-t0:.2f}s", flush=True)
