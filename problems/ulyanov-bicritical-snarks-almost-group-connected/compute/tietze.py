"""Tietze's graph (Petersen with one vertex truncated to a triangle): exact count of
non-admissible zero-sum boundaries via the full transfer automaton (automaton.py), plus
pipeline (level1_mitm + level2) cross-check and SAT check of examples."""
import networkx as nx
from automaton import nonadmissible
from level1_mitm import compute_bad_mitm
from level2 import level2
from satcheck import admissible
P = nx.petersen_graph()
G = P.copy()
nb = list(P[0])
G.remove_node(0)
G.add_edges_from([(10, 11), (11, 12), (12, 10), (10, nb[0]), (11, nb[1]), (12, nb[2])])
G = nx.convert_node_labels_to_integers(G)
assert all(d == 3 for _, d in G.degree()) and G.number_of_nodes() == 12
print('Tietze graph6:', nx.to_graph6_bytes(G, header=False).decode().strip())
for group in ('Z22', 'Z4'):
    N, ex, _, _ = nonadmissible(G, group, max_examples=10)
    nbad, bad, _ = compute_bad_mitm(G)
    tot = sum(len(level2(G, group, T)['nonadmissible']) for T in bad)
    nz = [b for b in ex if any(b.values())]
    print(group, 'full automaton non-admissible count', N, '| level1+level2 count', tot,
          '| example nonzero', [nz[0][v] for v in range(12)] if nz else None,
          '| SAT confirms non-admissible:', admissible(G, group, nz[0]) is None if nz else None)
