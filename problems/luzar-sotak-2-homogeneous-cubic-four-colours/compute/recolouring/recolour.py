#!/usr/bin/env python3
r"""Local-recolouring experiments on STUCK 2-homogeneous colourings (conflict graph complete, k>=5).

For each connected cubic graph on n vertices, enumerate ALL stuck colourings with k colours
(k in [kmin,kmax]) up to colour permutation (SAT + partition-blocking clauses), and for each:
  chi  : chromatic number of the conflict graph (= k, stuck)
  one  : does some single-vertex recolouring (to an existing or a fresh colour) give a 2-hom
         colouring c' with chi(C(c')) < k ?   (greedy one-step reduction)
  one4 : ... with chi(C(c')) <= 4 ?
  d    : min #vertices whose colour must change so that the result merges to <= 4 colours,
         i.e. min |V\S| s.t. exists 2-hom f:V->{0..3} and phi:{0..k-1}->{0..3} with f=phi o c on S.
Usage: recolour.py n kmin kmax
"""
import sys, json, itertools
import networkx as nx
from pysat.solvers import Cadical153
from pysat.card import CardEnc, EncType
from stuck import graphs, check, conflict, build

def chi(k, E):
    adj = {a: set() for a in range(k)}
    for a, b in E: adj[a].add(b); adj[b].add(a)
    for q in range(1, k + 1):
        col = {}
        order = sorted(range(k), key=lambda a: -len(adj[a]))
        def bt(i):
            if i == k: return True
            a = order[i]
            for c in range(q):
                if all(col.get(b) != c for b in adj[a]):
                    col[a] = c
                    if bt(i + 1): return True
                    del col[a]
            return False
        if bt(0): return q
    return k

def canon(col):
    m = {}; return tuple(m.setdefault(c, len(m)) for c in col)

def all_stuck(n, adj, k):
    cl, X = build(n, adj, k, stuck=True)
    if cl is None: return []
    top = max(abs(l) for c in cl for l in c)
    e = {}
    for u in range(n):
        for v in range(u + 1, n):
            top += 1; e[u, v] = top
            ys = []
            for c in range(k):
                top += 1; y = top
                cl += [[-y, X(u, c)], [-y, X(v, c)], [y, -X(u, c), -X(v, c)]]
                cl.append([-y, e[u, v]]); ys.append(y)
            cl.append([-e[u, v]] + ys)
    res = []
    with Cadical153(bootstrap_with=cl) as s:
        while s.solve():
            m = set(l for l in s.get_model() if l > 0)
            col = [next(c for c in range(k) if X(v, c) in m) for v in range(n)]
            res.append(canon(col))
            s.add_clause([(-e[u, v] if col[u] == col[v] else e[u, v]) for (u, v) in e])
    return res

def hom_ok(adj, col):
    return check(adj, col)

def single_moves(n, adj, col):
    k = len(set(col)); best = k
    for v in range(n):
        for c in list(range(k)) + [k]:
            if c == col[v]: continue
            c2 = list(col); c2[v] = c
            if not hom_ok(adj, c2): continue
            c2 = canon(c2); kk = len(set(c2))
            best = min(best, chi(kk, conflict(adj, c2)))
    return best

def dist4(n, adj, col):
    k = len(set(col))
    F = lambda v, c: v * 4 + c + 1          # f(v)=c
    P = lambda a, c: 4 * n + a * 4 + c + 1  # phi(a)=c
    S = lambda v: 4 * n + 4 * k + v + 1     # v in S (unchanged)
    top = 4 * n + 4 * k + n
    cl = []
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
        for c in range(4): cl.append([-S(v), -P(col[v], c), F(v, c)])
    for a in range(k):
        cl.append([P(a, c) for c in range(4)])
    for d in range(0, n + 1):
        enc = CardEnc.atleast([S(v) for v in range(n)], bound=n - d, top_id=top, encoding=EncType.seqcounter)
        with Cadical153(bootstrap_with=cl + enc.clauses) as s:
            if s.solve(): return d
    return None

if __name__ == "__main__":
    n, kmin, kmax = map(int, sys.argv[1:4])
    out = []
    for g6, adj in graphs(n):
        for k in range(kmin, kmax + 1):
            for col in all_stuck(n, adj, k):
                out.append(dict(g6=g6, k=k, col=col, one=single_moves(n, adj, col), d=dist4(n, adj, col)))
    from collections import Counter
    print("n", n, "stuck colourings:", len(out), "graphs:", len({o['g6'] for o in out}))
    print(" by k:", Counter(o['k'] for o in out))
    print(" best chi after one single-vertex recolouring:", Counter((o['k'], o['one']) for o in out))
    print(" d (min #recoloured vertices to reach a <=4-mergeable colouring):", Counter((o['k'], o['d']) for o in out))
    json.dump(out, open(f"/data/code/conjecturesgobrr/problems/luzar-sotak-2-homogeneous-cubic-four-colours/compute/recolouring/recolour_n{n}.json", "w"))
