"""RC2 MaxSAT: largest intersecting family NOT contained in any ear-star (mode ear) / any diagonal-star (mode diag).
Also mode 'max' with exhaustive enumeration of all maximum families (blocking clauses) to test uniqueness."""
import sys, time, json
from pysat.formula import WCNF
from pysat.examples.rc2 import RC2
from rc2_check import triangulations_by_flips
N = int(sys.argv[1]); mode = sys.argv[2]; t0 = time.time()
T = [frozenset(t) for t in triangulations_by_flips(N)]; n = len(T)
alld = sorted(set().union(*T))
ears = [tuple(sorted((i, (i+2) % N))) for i in range(N)]
w = WCNF()
for i in range(n):
    for j in range(i+1, n):
        if not (T[i] & T[j]): w.append([-(i+1), -(j+1)])
for i in range(n): w.append([i+1], weight=1)
if mode in ("ear", "diag"):
    for d in (ears if mode == "ear" else alld):
        w.append([i+1 for i in range(n) if d not in T[i]])
with RC2(w, solver="g4", adapt=True, exhaust=True, minz=True) as r:
    if mode == "max":
        sols = []
        for m in r.enumerate():
            if n - r.cost < len(sols and sols[0]) if False else False: break
            F = [i for i in range(n) if m[i] > 0]
            if sols and len(F) < len(sols[0]): break
            sols.append(F)
            r.add_clause([-(i+1) for i in F])
        print("RESULT N", N, "number of maximum families", len(sols), "size", len(sols[0]),
              "common diagonals:", [sorted(frozenset.intersection(*[T[i] for i in F])) for F in sols], "time", round(time.time()-t0, 1))
    else:
        m = r.compute(); F = [i for i in range(n) if m[i] > 0]
        assert all(T[a] & T[b] for a in F for b in F)
        print("RESULT N", N, "mode", mode, "max size", len(F), "time", round(time.time()-t0, 1))
        json.dump({"N": N, "mode": mode, "size": len(F), "family": [sorted(T[i]) for i in F]}, open(f"rc2_hm_{mode}_N{N}.json", "w"))
