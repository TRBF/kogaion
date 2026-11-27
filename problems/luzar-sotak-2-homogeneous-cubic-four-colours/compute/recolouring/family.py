#!/usr/bin/env python3
"""Family G_m = circulant C_{2m}(m-1, m) (m odd: prism C_m x K_2; m even: Moebius ladder on 2m vertices),
colouring c(i) = floor(i/2) (m colours). Check 2-homogeneity, conflict graph size and chi (via SAT)."""
from pysat.solvers import Cadical153
from stuck import check, conflict
def colourable(k, E, q):
    X = lambda a, c: a * q + c + 1
    cl = [[X(a, c) for c in range(q)] for a in range(k)]
    cl += [[-X(a, c), -X(b, c)] for a, b in E for c in range(q)]
    with Cadical153(bootstrap_with=cl) as s: return s.solve()
def chi(k, E):
    return next(q for q in range(1, k + 1) if colourable(k, E, q))
for m in range(3, 41):
    n = 2 * m
    adj = [sorted({(i + m - 1) % n, (i + m) % n, (i + m + 1) % n}) for i in range(n)]
    col = [i // 2 for i in range(n)]
    ok = check(adj, col); E = conflict(adj, col)
    print(m, "2hom", ok, "|E(C)|", len(E), "complete", len(E) == m * (m - 1) // 2, "chi(C)", chi(m, E) if ok else None, flush=True)
