"""Test: a 3-support {x,y,z} is Z22-non-admissible only if all three of G-x-y, G-x-z, G-y-z are non-colourable."""
import sys, itertools, networkx as nx
from small_cubic import boundary_set, colourable
for g6 in sys.argv[1:]:
    G = nx.convert_node_labels_to_integers(nx.from_graph6_bytes(g6.encode())); n = G.number_of_nodes()
    R2 = boundary_set(n, list(G.edges()), 'Z22')
    col = {p: colourable(G.subgraph([w for w in range(n) if w not in p]).copy()) for p in itertools.combinations(range(n), 2)}
    viol = 0; na = 0
    for x, y, z in itertools.combinations(range(n), 3):
        adm = R2[(1 << 2*x) + (2 << 2*y) + (3 << 2*z)]
        if not adm:
            na += 1
            if col[(x,y)] or col[(x,z)] or col[(y,z)]: viol += 1
    print(g6, 'non-admissible triples', na, 'with a colourable pair', viol)
