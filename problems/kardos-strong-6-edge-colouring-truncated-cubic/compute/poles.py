"""Gluing analysis across 2-edge cuts using boundary-state sets from tpole.
G = D1 u D2 + cut edges u1-u2, v1-v2. T(G) strongly 6-colourable iff exist states
(a,A,b,B) in S(D1), (a',A',b',B') in S(D2) with a=a', b=b', A∩A'=∅, B∩B'=∅."""
import sys, itertools, glob, random, subprocess, collections
import networkx as nx
PAIRS = {b: [(x, y) for x in range(6) for y in range(x + 1, 6) if x != b and y != b] for b in range(6)}
PERMS = list(itertools.permutations(range(6)))

def reps(mask):
    return [(0, frozenset((1, 2)), b, frozenset(PAIRS[b][r])) for b in range(6) for r in range(10) if mask[b * 10 + r] == '1']

def full(mask):
    out = set()
    for (a, A, b, B) in reps(mask):
        for p in PERMS:
            out.add((p[a], frozenset(p[i] for i in A), p[b], frozenset(p[i] for i in B)))
    return frozenset(out)

def swap(S):
    return frozenset((b, B, a, A) for (a, A, b, B) in S)

def compatible(S1, S2):
    # S1 closed under S6 -> enough to test s1 with a=0, A={1,2}
    idx = collections.defaultdict(list)
    for (a, A, b, B) in S2:
        if a == 0 and not (A & {1, 2}):
            idx[b].append(B)
    for (a, A, b, B) in S1:
        if a == 0 and A == {1, 2}:
            for B2 in idx[b]:
                if not (B & B2):
                    return True
    return False

def load(files):
    L = []
    for f in files:
        for line in open(f):
            g6, u, v, mask = line.split()
            assert '?' not in mask
            L.append((g6, int(u), int(v), mask))
    return L

def glue(g1, u1, v1, g2, u2, v2):
    G1 = nx.from_graph6_bytes(g1.encode()); G2 = nx.from_graph6_bytes(g2.encode())
    G = nx.disjoint_union(G1, G2); k = G1.number_of_nodes()
    G.add_edge(u1, u2 + k); G.add_edge(v1, v2 + k)
    return G

def tcol_check(graphs):
    data = b''.join(nx.to_graph6_bytes(G, header=False) for G in graphs)
    out = subprocess.run(['./tcol', '-a', '-l50000'], input=data, capture_output=True).stdout.decode().split('\n')
    return [l.startswith('OK') for l in out if l]
