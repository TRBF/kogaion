"""Is the subgraph G_S of KG_s(n,k) induced by sets avoiding a set S of elements already non-c-colourable
(c = n-sk+s-1)? S = {0} or an arc. Uses clique fixing. usage: avoid_test.py s k n r  (S = {0..r-1})"""
import sys, time
from pysat.solvers import Cadical195
from kg import build
from encode import find_clique
s, k, n, r = map(int, sys.argv[1:5]); c = n - s*k + s - 1
V, masks, E, adj = build(n, k, s, check=False)
Sm = (1 << r) - 1
keep = [v for v in range(len(V)) if masks[v] & Sm == 0]
Vs = [V[v] for v in keep]; ms = [masks[v] for v in keep]
Q = find_clique(Vs, ms, n, k)[:c]
var = lambda v, j: v*c + j + 1
S = Cadical195()
for v in range(len(Vs)): S.add_clause([var(v, j) for j in range(c)])
for a in range(len(Vs)):
    for b in range(a+1, len(Vs)):
        if ms[a] & ms[b] == 0:
            for j in range(c): S.add_clause([-var(a, j), -var(b, j)])
for j, v in enumerate(Q): S.add_clause([var(v, j)])
t0 = time.time(); res = S.solve()
print(f"s={s} k={k} n={n} avoid {{0..{r-1}}}: |G|={len(Vs)} of {len(V)}; c={c}: {'c-colourable' if res else 'NOT c-colourable'} ({time.time()-t0:.1f}s)")
