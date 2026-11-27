"""Independent exact computation of alpha(KG(T_N)) with PySAT's RC2 MaxSAT solver (core-guided, different code base
from CP-SAT). Hard: (-x_i v -x_j) for diagonal-disjoint pairs. Soft: (x_i) weight 1. alpha = n - cost.
Uses its own triangulation enumeration (non-recursive-cache, via flips from the fan) to avoid sharing code with tri.py."""
import sys, time
from pysat.formula import WCNF
from pysat.examples.rc2 import RC2

def triangulations_by_flips(N):
    # vertices 0..N-1; a triangulation = frozenset of diagonals (a,b) a<b; generate the flip graph by BFS from the fan at 0
    def crosses(d, e):
        a, b = d; c, f = e
        return (a < c < b < f) or (c < a < f < b)
    alld = [(a, b) for a in range(N) for b in range(a+2, N) if (a, b) != (0, N-1)]
    fan = frozenset((0, k) for k in range(2, N-1))
    seen = {fan}; stack = [fan]
    while stack:
        t = stack.pop()
        for d in t:
            rest = t - {d}
            for e in alld:
                if e != d and e not in rest and all(not crosses(e, g) for g in rest):
                    u = rest | {e}
                    if u not in seen: seen.add(u); stack.append(u)
    return sorted(sorted(t) for t in seen)

if __name__ == "__main__":
    N = int(sys.argv[1]); t0 = time.time()
    T = [frozenset(t) for t in triangulations_by_flips(N)]
    n = len(T); print("N", N, "triangulations", n, flush=True)
    w = WCNF()
    for i in range(n):
        for j in range(i+1, n):
            if not (T[i] & T[j]): w.append([-(i+1), -(j+1)])
    for i in range(n): w.append([i+1], weight=1)
    with RC2(w, solver=sys.argv[2] if len(sys.argv) > 2 else "g4", adapt=True, exhaust=True, minz=True) as r:
        m = r.compute(); cost = r.cost
    F = [T[i] for i in range(n) if m[i] > 0]
    assert all(F[a] & F[b] for a in range(len(F)) for b in range(a+1, len(F)))
    common = frozenset.intersection(*F)
    print("RESULT N", N, "alpha =", n - cost, "optimal family common diagonals:", sorted(common), "time", round(time.time()-t0, 1))
