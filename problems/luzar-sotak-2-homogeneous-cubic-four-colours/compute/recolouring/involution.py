#!/usr/bin/env python3
"""Involution-type 2-homogeneous colourings: s(s(v)) = v for all v (the 'single' edges form a perfect matching M).
For each connected cubic graph on n vertices, test
  I_any : involution-type 2-hom colouring with <= n colours exists
  I_4   : involution-type 2-hom colouring with <= 4 colours exists
  h4    : any 2-hom colouring with <= 4 colours exists
Usage: involution.py n
"""
import sys
from collections import Counter
from pysat.solvers import Cadical153
from stuck import graphs, check

def enc(n, adj, k, invol):
    X = lambda v, c: v * k + c + 1
    top = [n * k]
    def new():
        top[0] += 1; return top[0]
    cl = []
    for v in range(n):
        cl.append([X(v, c) for c in range(k)])
        for c in range(k):
            for d in range(c + 1, k): cl.append([-X(v, c), -X(v, d)])
        for u in adj[v]:
            if u > v:
                for c in range(k): cl.append([-X(u, c), -X(v, c)])
    EQ = {}
    def eq(p, q):
        key = (min(p, q), max(p, q))
        if key in EQ: return EQ[key]
        z = new(); EQ[key] = z
        ys = []
        for c in range(k):
            y = new(); ys.append(y)
            cl.extend([[-y, X(p, c)], [-y, X(q, c)], [y, -X(p, c), -X(q, c)], [-y, z]])
        cl.append([-z] + ys)
        return z
    for v in range(n):
        a, b, c3 = adj[v]
        for c in range(k): cl.append([-X(a, c), -X(b, c), -X(c3, c)])
        cl.append([eq(a, b), eq(a, c3), eq(b, c3)])
    if invol:
        def opp(u, v):  # EQ var of the two neighbours of u other than v  <-> v is single of u
            w = [x for x in adj[u] if x != v]; return eq(w[0], w[1])
        for u in range(n):
            for v in adj[u]:
                if u < v:
                    a, b = opp(u, v), opp(v, u); cl += [[-a, b], [a, -b]]
    cl.append([X(0, 0)])
    return cl, X

def sat(n, adj, k, invol):
    cl, X = enc(n, adj, k, invol)
    with Cadical153(bootstrap_with=cl) as s:
        if not s.solve(): return None
        m = set(l for l in s.get_model() if l > 0)
        col = [next(c for c in range(k) if X(v, c) in m) for v in range(n)]
    assert check(adj, col)
    if invol:
        sg = lambda v: next(u for u in adj[v] if sum(col[w] == col[u] for w in adj[v]) == 1)
        assert all(sg(sg(v)) == v for v in range(n))
    return col

if __name__ == "__main__":
    n = int(sys.argv[1]); cnt = Counter(); bad = []
    for g6, adj in graphs(n):
        Ia = sat(n, adj, n, True) is not None
        I4 = sat(n, adj, 4, True) is not None if Ia else False
        h4 = sat(n, adj, 4, False) is not None
        cnt[(Ia, I4, h4)] += 1
        if Ia and not I4: bad.append(g6)
    print("n", n, "(I_any, I_4, h<=4):", dict(cnt))
    print(" involution-type exists but no involution-type 4-colouring:", len(bad), bad[:10])
