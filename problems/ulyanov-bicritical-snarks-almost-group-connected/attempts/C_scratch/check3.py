"""Sanity check of Lemma 4 (3-support: Z22-admissibility independent of values and equal to Z4-admissibility)
on the class-2 cubic graphs with 10 vertices, and on n=12 for Z22-vs-Z4 (memory ~1GB)."""
import sys, itertools, networkx as nx
from small_cubic import boundary_set
for g6 in sys.argv[1:]:
    G = nx.convert_node_labels_to_integers(nx.from_graph6_bytes(g6.encode())); n = G.number_of_nodes()
    R2 = boundary_set(n, list(G.edges()), 'Z22'); R4 = boundary_set(n, list(G.edges()), 'Z4')
    bad = 0; nonadm = 0
    for x, y, z in itertools.combinations(range(n), 3):
        v2 = {R2[(a << 2*x) + (b << 2*y) + ((a ^ b) << 2*z)] for a in (1,2,3) for b in (1,2,3) if a != b}
        v4 = set()
        for (a, b, c) in [(1,1,2),(1,2,1),(2,1,1),(3,3,2),(3,2,3),(2,3,3)]:
            v4.add(R4[(a << 2*x) + (b << 2*y) + (c << 2*z)])
        if len(v2) > 1 or len(v4) > 1 or v2 != v4: bad += 1
        if False in v2: nonadm += 1
    print(g6, 'violations', bad, 'non-admissible triples', nonadm)
