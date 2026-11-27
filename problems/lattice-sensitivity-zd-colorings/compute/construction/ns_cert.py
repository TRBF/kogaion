"""Exact certificates: for degree bound D and d, find nodes 0=t0<1=t1<t2<...<t_{D+1}<=d (integers) with
divided-difference weights w_j = 1/prod_{l!=j}(t_j-t_l) such that
   w_1 + sum_{j>=2, w_j<0} w_j > 0.
Since sum_j w_j P(t_j) = 0 for every polynomial of degree <= D, P(0)=0, P(1)=1 and 0<=P(t_j)<=1 give
   0 = w_1 + sum_{j>=2} w_j P(t_j) >= w_1 + sum_{j>=2,w_j<0} w_j > 0, contradiction.
(We choose the sign so that w_1>0; if w_1<0 multiply all weights by -1.)"""
import itertools, sys
from fractions import Fraction as F

def cert(D, d):
    best = None
    for rest in itertools.combinations(range(2, d + 1), D):
        t = (0, 1) + rest
        w = []
        for j in range(len(t)):
            p = 1
            for l in range(len(t)):
                if l != j: p *= (t[j] - t[l])
            w.append(F(1, p))
        if w[1] < 0: w = [-x for x in w]
        val = w[1] + sum(x for x in w[2:] if x < 0)
        if val > 0 and (best is None or val > best[0]):
            best = (val, t)
    return best

for D, d in [(1, 2), (2, 4), (3, 7), (4, 11), (5, 16), (9, 48)]:
    if D >= 6:
        continue
    print(D, d, cert(D, d))
