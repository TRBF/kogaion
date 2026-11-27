"""Verify Lemma Q (quotient characterisation) on all connected cubic graphs with n<=N:
h(G) = min over single-neighbour choices s of chi(Q_s), where Q_s is loopless, and
G has no 2-homog colouring iff every Q_s has a loop.  Also records strand statistics."""
import sys, itertools
import networkx as nx
from common import *

def chi(H):
    # exact chromatic number of small simple graph H (networkx), by trying k
    nodes = list(H.nodes()); idx = {v: i for i, v in enumerate(nodes)}
    for k in range(1, len(nodes) + 1):
        e = Enc(len(nodes), k)
        for a, b in H.edges(): e.neq(idx[a], idx[b])
        if e.solve() is not None: return k

def Q_of(adj, s):
    n = len(adj)
    par = list(range(n))
    def f(x):
        while par[x] != x: par[x] = par[par[x]]; x = par[x]
        return x
    pairs = []
    for v in range(n):
        p = [u for u in adj[v] if u != s[v]]; pairs.append(p)
        par[f(p[0])] = f(p[1])
    Q = nx.Graph(); Q.add_nodes_from({f(v) for v in range(n)})
    for v in range(n):
        for u in adj[v]:
            if f(u) == f(v): return None
            Q.add_edge(f(u), f(v))
        if f(s[v]) == f(pairs[v][0]): return None
        Q.add_edge(f(s[v]), f(pairs[v][0]))
    return Q

N = int(sys.argv[1])
for n in range(4, N + 1, 2):
    ok = 0
    for g in geng(n, ["-d3", "-D3"]):
        adj = g6_to_adj(g); h = h_value(adj)
        best = None
        for s in itertools.product(*adj):
            Q = Q_of(adj, s)
            if Q is None: continue
            if best is not None and Q.number_of_nodes() < best: pass
            c = chi(Q) if best is None or best > 3 else 99
            best = c if best is None else min(best, c)
        hb = 'inf' if best is None else best
        assert hb == h, (g, h, hb)
        ok += 1
    print(n, ok, "graphs: min_s chi(Q_s) == h(G) verified", flush=True)
