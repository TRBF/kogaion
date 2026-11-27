"""Exact infeasibility certificates for: deg P<=D, P(0)=0, P(1)=1, 0<=P(j)<=1 (j=0..d).
Find via LP: maximise P(1) s.t. P(0)=0, 0<=P(j)<=1 on {0..d}; if max<1 infeasible. The dual optimum is supported on
D+1 nodes among {1..d} (plus node 0): we take active nodes, then verify exactly with divided differences on
{0} U active nodes (D+2 nodes total) as in ns_cert.py."""
import numpy as np, itertools, sys
from scipy.optimize import linprog
from math import comb
from fractions import Fraction as F

def lp_max(D, d):
    A_ub, b_ub = [], []
    for j in range(d + 1):
        row = [comb(j, m) for m in range(D + 1)]
        A_ub.append(row); b_ub.append(1.0)
        A_ub.append([-v for v in row]); b_ub.append(0.0)
    c = -np.array([comb(1, m) for m in range(D + 1)], float)
    A_eq = [[comb(0, m) for m in range(D + 1)]]
    res = linprog(c, A_ub=np.array(A_ub, float), b_ub=b_ub, A_eq=A_eq, b_eq=[0.0],
                  bounds=[(None, None)] * (D + 1), method='highs')
    coef = res.x
    vals = [sum(coef[m] * comb(j, m) for m in range(D + 1)) for j in range(d + 1)]
    return -res.fun, vals, res

def exact_check(t):
    w = []
    for j in range(len(t)):
        p = 1
        for l in range(len(t)):
            if l != j: p *= (t[j] - t[l])
        w.append(F(1, p))
    if w[1] < 0: w = [-x for x in w]
    return w[1] + sum(x for x in w[2:] if x < 0)

def certificate(D, d):
    mx, vals, res = lp_max(D, d)
    # active nodes: where P(j) is at 0 or 1 (j>=2), pick those with smallest slack
    slack = [(min(abs(vals[j]), abs(vals[j] - 1)), j) for j in range(2, d + 1)]
    slack.sort()
    cand = sorted(j for _, j in slack[:D + 3])
    for rest in itertools.combinations(cand, D):
        t = (0, 1) + tuple(rest)
        v = exact_check(t)
        if v > 0:
            return mx, t, v
    return mx, None, None

if __name__ == '__main__':
    for D in map(int, sys.argv[1:]):
        # find smallest d with LP max < 1 and exact certificate
        d = D + 1
        while True:
            mx, t, v = certificate(D, d)
            if t is not None:
                print('D=%d: deg<=D impossible for d>=%d ; nodes %s ; margin %s ; (LP max P(1) at d=%d: %.6f)' % (D, d, t, v, d, mx), flush=True)
                break
            d += 1
