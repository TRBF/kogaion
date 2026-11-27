"""Numerical Lovasz theta of KG(T_N) (heuristic, floating point) - to see if theta could certify alpha."""
import sys, cvxpy as cp, numpy as np
from common import setup
N = int(sys.argv[1]); D, T, vp, orb, reps, nb = setup(N); n = len(T)
X = cp.Variable((n, n), symmetric=True)
cons = [X >> 0, cp.trace(X) == 1]
cons += [X[i, j] == 0 for i in range(n) for j in range(i+1, n) if nb[i] >> j & 1]
p = cp.Problem(cp.Maximize(cp.sum(X)), cons); p.solve(solver=sys.argv[2] if len(sys.argv) > 2 else "CLARABEL")
print("N", N, "theta ~", p.value)
