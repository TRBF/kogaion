"""Max d such that a real polynomial P of degree <= D exists with P(0)=0, P(1)=1, 0<=P(j)<=1 for j=0..d.
(Symmetrisation of g; if infeasible, no Boolean g on d bits with deg<=D, g(0)=0, g(e_i)=1.)
Exact rational LP via simple check: we use scipy for feasibility, then exact verification of infeasibility
by a Farkas certificate is not attempted; we report LP status (double precision)."""
import numpy as np
from scipy.optimize import linprog
from math import comb

def feasible(D, d):
    # basis: binomial basis comb(x, m), m=0..D (integer-valued, well-conditioned-ish)
    A_ub, b_ub = [], []
    for j in range(d + 1):
        row = [comb(j, m) for m in range(D + 1)]
        A_ub.append(row); b_ub.append(1.0)
        A_ub.append([-v for v in row]); b_ub.append(0.0)
    A_eq = [[comb(0, m) for m in range(D + 1)], [comb(1, m) for m in range(D + 1)]]
    b_eq = [0.0, 1.0]
    res = linprog(np.zeros(D + 1), A_ub=np.array(A_ub, float), b_ub=b_ub, A_eq=np.array(A_eq, float), b_eq=b_eq,
                  bounds=[(None, None)] * (D + 1), method='highs')
    return res.status == 0

for D in range(1, 10):
    d = 1
    while feasible(D, d + 1):
        d += 1
        if d > 2000: break
    print('D=%d  max d=%d   2D^2=%d  D^2=%d' % (D, d, 2 * D * D, D * D))
