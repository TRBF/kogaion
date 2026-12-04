"""Brute force: enumerate all nz f, collect image of boundary map; compare to DFA."""
import sys, itertools
import numpy as np
import networkx as nx
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from v1dfa import count_nonadmissible, Z4, Z22


def brute(G, A):
    nodes = list(G.nodes()); pos = {v: i for i, v in enumerate(nodes)}
    E = [(pos[u], pos[v]) for u, v in G.edges()]
    m = len(E); n = len(nodes)
    seen = set()
    # chunk over first edges
    k = min(m, 10)
    tail = np.array(list(itertools.product((1, 2, 3), repeat=k)), dtype=np.int64)  # (3^k,k)
    for head in itertools.product((1, 2, 3), repeat=m - k):
        f = np.concatenate([np.tile(np.array(head, dtype=np.int64), (len(tail), 1)), tail], axis=1)
        b = np.zeros((len(tail), n), dtype=np.int64)
        for j, (u, v) in enumerate(E):
            if A == Z22:
                b[:, u] ^= f[:, j]; b[:, v] ^= f[:, j]
            else:
                b[:, u] += f[:, j]; b[:, v] -= f[:, j]
        if A == Z4:
            b %= 4
        code = (b * (4 ** np.arange(n))).sum(axis=1)
        seen.update(np.unique(code).tolist())
    return 4 ** (n - 1) - len(seen)


if __name__=='__main__':
  tests = {'K4': nx.complete_graph(4), 'K33': nx.complete_bipartite_graph(3, 3),
           'prism': nx.circular_ladder_graph(3), 'cube': nx.hypercube_graph(3),
           'Petersen': nx.petersen_graph()}
  for seed in range(3):
      tests[f'rand10_{seed}'] = nx.random_regular_graph(3, 10, seed=seed)
  tests['mult_rand12'] = nx.random_regular_graph(3, 12, seed=7)
  for name, G in tests.items():
      G = nx.convert_node_labels_to_integers(G)
      for A in (Z22, Z4):
          if G.number_of_edges() > 18 and name != 'Petersen':
              bb = None
          else:
              bb = brute(G, A)
          d = count_nonadmissible(G, A)['nonadm_zero_sum']
          print(name, A, 'brute', bb, 'dfa', d, flush=True)
