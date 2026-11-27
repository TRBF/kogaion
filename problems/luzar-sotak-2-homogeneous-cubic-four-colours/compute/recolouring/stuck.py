#!/usr/bin/env python3
"""Search for 'stuck' 2-homogeneous colourings of cubic graphs.

Conflict graph C(c) on the colour set: a ~ b iff {a,b} subset of T(v) := {c(v)} u c(N(v)) for some v
(equivalently: an edge of G joins colours a,b, or some N(v) contains both a and b).
Merging colours via a map phi preserves 2-homogeneity iff phi is a proper colouring of C(c).
A colouring is STUCK if C(c) is complete (no two colours can be merged).
chi(C(c)) >= 5 for some c  <=>  some stuck colouring with >= 5 colours exists (on that graph).

Usage: stuck.py n kmin kmax   -> for each connected cubic graph on n vertices, for k in [kmin,kmax],
   SAT: exists 2-hom colouring using exactly the k colours 0..k-1 with C = K_k ?
"""
import sys, json, subprocess, itertools
import networkx as nx
from pysat.solvers import Cadical153

GENG = "/data/code/conjecturesgobrr/tools/nauty2_8_9/geng"

def graphs(n):
    out = subprocess.run([GENG, "-cq", "-d3", "-D3", str(n)], capture_output=True, text=True).stdout.split()
    for s in out:
        G = nx.from_graph6_bytes(s.encode())
        yield s, [sorted(G[v]) for v in range(n)]

def check(adj, col):
    for v in range(len(adj)):
        if any(col[u] == col[v] for u in adj[v]): return False
        if len({col[u] for u in adj[v]}) != 2: return False
    return True

def conflict(adj, col):
    E = set()
    for v in range(len(adj)):
        T = {col[v]} | {col[u] for u in adj[v]}
        for a, b in itertools.combinations(sorted(T), 2): E.add((a, b))
    return E

def build(n, adj, k, stuck=True, extra=None):
    cnt = [n * k]
    X = lambda v, c: v * k + c + 1
    def new():
        cnt[0] += 1; return cnt[0]
    cl = []
    for v in range(n):
        cl.append([X(v, c) for c in range(k)])
        for c in range(k):
            for d in range(c + 1, k): cl.append([-X(v, c), -X(v, d)])
    for v in range(n):
        for u in adj[v]:
            if u > v:
                for c in range(k): cl.append([-X(u, c), -X(v, c)])
    for v in range(n):
        a, b, c3 = adj[v]
        for c in range(k): cl.append([-X(a, c), -X(b, c), -X(c3, c)])
        big = []
        for (p, q) in ((a, b), (a, c3), (b, c3)):
            if q in adj[p]: continue
            for c in range(k):
                y = new(); cl += [[-y, X(p, c)], [-y, X(q, c)]]; big.append(y)
        if not big: return None, X
        cl.append(big)
    # every colour used
    for c in range(k): cl.append([X(v, c) for v in range(n)])
    if stuck:
        # t[v][a] <-> a in T(v)  (only need ->)
        t = {}
        for v in range(n):
            for a in range(k):
                z = new(); t[v, a] = z
                cl.append([-z] + [X(v, a)] + [X(u, a) for u in adj[v]])
        for a in range(k):
            for b in range(a + 1, k):
                big = []
                for v in range(n):
                    y = new(); cl += [[-y, t[v, a]], [-y, t[v, b]]]; big.append(y)
                cl.append(big)
    # symmetry: vertex 0 colour 0
    cl.append([X(0, 0)])
    if extra: cl += extra(X)
    return cl, X

def find(n, adj, k, stuck=True, extra=None, solver_assumptions=None):
    cl, X = build(n, adj, k, stuck, extra)
    if cl is None: return None
    with Cadical153(bootstrap_with=cl) as s:
        if not s.solve(): return None
        m = set(l for l in s.get_model() if l > 0)
        col = [next(c for c in range(k) if X(v, c) in m) for v in range(n)]
    assert check(adj, col) and len(set(col)) == k
    if stuck: assert len(conflict(adj, col)) == k * (k - 1) // 2
    return col

if __name__ == "__main__":
    n, kmin, kmax = map(int, sys.argv[1:4])
    res = {}
    for s, adj in graphs(n):
        for k in range(kmin, kmax + 1):
            col = find(n, adj, k)
            if col is not None:
                res.setdefault(k, []).append((s, col))
    print(json.dumps({"n": n, "counts": {k: len(v) for k, v in res.items()},
                      "examples": {k: v[:5] for k, v in res.items()}}))
    json.dump(res, open(f"/data/code/conjecturesgobrr/problems/luzar-sotak-2-homogeneous-cubic-four-colours/compute/recolouring/stuck_n{n}.json", "w"))
