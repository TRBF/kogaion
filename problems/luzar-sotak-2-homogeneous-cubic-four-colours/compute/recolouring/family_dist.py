#!/usr/bin/env python3
"""For G_m = C_{2m}(m-1,m) with the stuck-ish colouring c(i)=floor(i/2) (chi(C(c))>=5 for m=5 and m = 2 mod 4):
 dT = min #vertices v at which the single changes, over all 2-hom colourings with <= 4 colours (type distance)
 dC = min #vertices to recolour (modulo merging the old colours) to reach a 2-hom colouring with <= 4 colours."""
import sys
from pysat.solvers import Cadical153
from pysat.card import CardEnc, EncType
from recolour import dist4

def type_dist(n, adj, col):
    F = lambda v, c: v * 4 + c + 1
    top = 4 * n; cl = []
    for v in range(n):
        cl.append([F(v, c) for c in range(4)])
        for c in range(4):
            for d in range(c + 1, 4): cl.append([-F(v, c), -F(v, d)])
        for u in adj[v]:
            if u > v:
                for c in range(4): cl.append([-F(u, c), -F(v, c)])
        a, b, c3 = adj[v]
        for c in range(4): cl.append([-F(a, c), -F(b, c), -F(c3, c)])
        big = []
        for (p, q) in ((a, b), (a, c3), (b, c3)):
            if q in adj[p]: continue
            for c in range(4):
                top += 1; cl += [[-top, F(p, c)], [-top, F(q, c)]]; big.append(top)
        cl.append(big)
    keep = []
    for v in range(n):
        p, q = [u for u in adj[v] if sum(col[w] == col[u] for w in adj[v]) == 2]
        top += 1; k = top; keep.append(k)   # k -> f(p) = f(q)
        for c in range(4): cl.append([-k, -F(p, c), F(q, c)])
    for d in range(n + 1):
        enc = CardEnc.atleast(keep, bound=n - d, top_id=top, encoding=EncType.seqcounter)
        with Cadical153(bootstrap_with=cl + enc.clauses) as s:
            if s.solve(): return d

for m in map(int, sys.argv[1:]):
    n = 2 * m
    adj = [sorted({(i + m - 1) % n, (i + m) % n, (i + m + 1) % n}) for i in range(n)]
    col = [i // 2 for i in range(n)]
    print("m", m, "n", n, "dT", type_dist(n, adj, col), "dC", dist4(n, adj, col), flush=True)
