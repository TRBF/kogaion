"""Criterion check (solver B).
Encoding: A = {0,1,2,3}; Z4 integer mod 4; Z22: 1=(1,0), 2=(0,1), 3=(1,1) (xor).
b = t + 2*beta (t, beta in {0,1}).
Criterion: b admissible iff exists H subset E with odd(H)=T and for every component K of (V,H)
  sum_K beta == |K| - eps*|T cap K|/2 (mod 2), eps = 1 for Z4, 0 for Z22.
Validate against brute force; then compare Z4 vs Z22 non-admissible sets.
"""
import itertools, sys
import networkx as nx
import numpy as np


def brute(G, group):
    n = G.number_of_nodes(); E = list(G.edges())
    adm = set()
    for f in itertools.product((1, 2, 3), repeat=len(E)):
        b = [0] * n
        for (u, v), x in zip(E, f):
            if group == 'Z22':
                b[u] ^= x; b[v] ^= x
            else:
                b[u] = (b[u] + x) % 4; b[v] = (b[v] - x) % 4
        adm.add(tuple(b))
    return adm


def comps(n, Hedges):
    p = list(range(n))
    def fd(x):
        while p[x] != x:
            p[x] = p[p[x]]; x = p[x]
        return x
    for u, v in Hedges:
        a, b = fd(u), fd(v)
        if a != b: p[a] = b
    d = {}
    for v in range(n): d.setdefault(fd(v), []).append(v)
    return list(d.values())


def crit(G, group):
    n = G.number_of_nodes(); E = list(G.edges()); m = len(E)
    eps = 1 if group == 'Z4' else 0
    seen = set(); adm = set()
    for mask in range(1 << m):
        H = [E[i] for i in range(m) if mask >> i & 1]
        deg = [0] * n
        for u, v in H: deg[u] += 1; deg[v] += 1
        T = tuple(d % 2 for d in deg)
        Ks = comps(n, H)
        key = (T, tuple(sorted((tuple(K), (len(K) - eps * sum(T[v] for v in K) // 2) % 2) for K in Ks)))
        if key in seen: continue
        seen.add(key)
        for beta in itertools.product((0, 1), repeat=n):
            if all(sum(beta[v] for v in K) % 2 == r for K, r in key[1]):
                adm.add(tuple(T[v] + 2 * beta[v] for v in range(n)))
    return adm


def zerosum(n, group):
    out = []
    for b in itertools.product(range(4), repeat=n):
        s = 0
        for x in b:
            s = (s ^ x) if group == 'Z22' else (s + x) % 4
        if s == 0: out.append(b)
    return out


if __name__ == '__main__':
    gs = [('K4', nx.complete_graph(4)), ('K33', nx.complete_bipartite_graph(3, 3)), ('prism', nx.circular_ladder_graph(3))]
    for s in range(6):
        gs.append(('r8_%d' % s, nx.random_regular_graph(3, 8, seed=s)))
    for name, G in gs:
        G = nx.convert_node_labels_to_integers(G)
        n = G.number_of_nodes()
        for grp in ('Z4', 'Z22'):
            a1 = brute(G, grp); a2 = crit(G, grp)
            zs = zerosum(n, grp)
            assert a1 <= set(zs)
            print(name, grp, 'criterion==brute:', a1 == a2, 'nonadm', len(zs) - len(a1))
