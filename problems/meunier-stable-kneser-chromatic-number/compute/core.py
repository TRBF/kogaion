"""Find a small vertex subset H of KG_s(n,k) with no proper c-colouring (c = n-sk+s-1),
via selector-variable UNSAT cores + deletion minimisation (pysat Cadical195).
Clique vertices are always kept (so clique-colour fixing stays valid). usage: core.py s k n [minimise]"""
import sys, json, time
from pysat.solvers import Cadical195
from encode import find_clique
from kg import build

def gaps(K, n):
    K = sorted(K); return tuple(sorted(((K[(i+1)%len(K)] - K[i]) % n) for i in range(len(K))))

def solver_for(V, masks, E, c, Q, sub):
    var = lambda v, j: v * c + j + 1
    N = len(V); sel = lambda v: N * c + v + 1
    S = Cadical195()
    subset = set(sub)
    for v in sub: S.add_clause([-sel(v)] + [var(v, j) for j in range(c)])
    for a, b in E:
        if a in subset and b in subset:
            for j in range(c): S.add_clause([-var(a, j), -var(b, j)])
    for j, v in enumerate(Q): S.add_clause([var(v, j)])
    return S, sel

s, k, n = map(int, sys.argv[1:4]); minimise = len(sys.argv) > 4
c = n - s*k + s - 1
V, masks, E, adj = build(n, k, s, check=False)
Q = find_clique(V, masks, n, k)[:c]
cur = list(range(len(V)))
t0 = time.time()
S, sel = solver_for(V, masks, E, c, Q, cur)
assert not S.solve(assumptions=[sel(v) for v in cur])
core = sorted(set(abs(l) - len(V)*c - 1 for l in S.get_core()) | set(Q))
S.delete()
print("initial core size", len(core), "of", len(V), flush=True)
if minimise:
    i = 0
    while i < len(core):
        v = core[i]
        if v in Q: i += 1; continue
        trial = core[:i] + core[i+1:]
        S, sel = solver_for(V, masks, E, c, Q, trial)
        r = S.solve(assumptions=[sel(u) for u in trial])
        if not r:
            cc = set(abs(l) - len(V)*c - 1 for l in S.get_core()) | set(Q)
            core = sorted(x for x in trial if x in cc); # keep order
            i = core.index(v) if v in core else sum(1 for x in core if x < v)
        else:
            i += 1
        S.delete()
from collections import Counter
print(f"s={s} k={k} n={n} c={c} |V|={len(V)} core={len(core)} time={time.time()-t0:.1f}s")
print("gap-pattern histogram core:", sorted(Counter(gaps(V[v], n) for v in core).items()))
print("gap-pattern histogram all :", sorted(Counter(gaps(V[v], n) for v in range(len(V))).items()))
json.dump({"s": s, "k": k, "n": n, "c": c, "clique": [sorted(V[v]) for v in Q], "core": [sorted(V[v]) for v in core]},
          open(f"core_s{s}_k{k}_n{n}.json", "w"))
