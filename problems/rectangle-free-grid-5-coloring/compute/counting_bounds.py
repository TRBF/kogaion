#!/usr/bin/env python3
"""Re-derive counting upper bounds for 5-colourability of n x m grids (exact integer arithmetic).
Bound A (pair counting, rows): each column's n cells split into 5 colour classes; column j uses
  mu(n) = min sum_k C(a_k,2) (balanced split) monochromatic (colour,row-pair) slots, each slot used at most
  once overall -> m*mu(n) <= 5*C(n,2).  Same with roles swapped (Bound A').
Bound B (Roman/Reiman-type Zarankiewicz bound per colour class): a C4-free bipartite graph between n rows and
  m columns has <= R(n,m) edges where R(n,m) = max sum c_j s.t. sum C(c_j,2) <= C(n,2), 0<=c_j<=n (greedy balanced),
  and also <= R(m,n).  Need ceil(nm/5) <= min(R(n,m),R(m,n)).  (B is implied by A here but computed as a check.)"""
from math import comb
def mu(n, c=5):
    q, r = divmod(n, c); return r*comb(q+1, 2) + (c-r)*comb(q, 2)
def R(n, m):
    # maximise sum of m column degrees with sum C(c,2) <= C(n,2): raise degrees greedily in balanced order
    budget = comb(n, 2); deg = [0]*m; e = 0
    while True:
        j = min(range(m), key=lambda t: deg[t])
        cost = deg[j]  # C(d+1,2)-C(d,2) = d
        if deg[j] >= n or cost > budget: return e
        budget -= cost; deg[j] += 1; e += 1
def ok(n, m):
    if m*mu(n) > 5*comb(n, 2) or n*mu(m) > 5*comb(m, 2): return False
    if -(-n*m//5) > min(R(n, m), R(m, n)): return False
    return True
known_col = {}  # filled from report: max known colourable width
if __name__ == '__main__':
    for n in range(6, 31):
        mx = max(m for m in range(n, 200) if ok(n, m)) if ok(n, n) else None
        print(n, 'max width allowed by counting:', mx)
