"""Count N_b = #{f nowhere-zero : boundary f = b} for small cubic graphs; look at parity / structure.
Usage: python counts.py <graph6> group
"""
import sys
import numpy as np
import networkx as nx
from collections import Counter


def count_set(n, edges, group):
    N = 4 ** n
    idx = np.arange(N, dtype=np.int64)
    R = np.zeros(N, dtype=np.int64)
    R[0] = 1
    for (x, y) in edges:
        new = np.zeros(N, dtype=np.int64)
        for a in (1, 2, 3):
            if group == 'Z22':
                src = idx ^ ((a << (2 * x)) | (a << (2 * y)))
            else:
                dx = (idx >> (2 * x)) & 3
                ndx = (dx - a) & 3
                t = idx + ((ndx - dx) << (2 * x))
                dy = (t >> (2 * y)) & 3
                ndy = (dy + a) & 3
                src = t + ((ndy - dy) << (2 * y))
            new += R[src]
        R = new
    return R


if __name__ == '__main__':
    G = nx.convert_node_labels_to_integers(nx.from_graph6_bytes(sys.argv[1].encode()))
    n = G.number_of_nodes()
    group = sys.argv[2]
    R = count_set(n, list(G.edges()), group)
    idx = np.arange(4 ** n)
    s = np.zeros(4 ** n, dtype=np.int64); supp = np.zeros(4 ** n, dtype=np.int64)
    for x in range(n):
        d = (idx >> (2 * x)) & 3
        s = (s ^ d) if group == 'Z22' else (s + d) & 3
        supp += d != 0
    zs = s == 0
    for k in range(n + 1):
        m = zs & (supp == k)
        if m.any():
            vals = R[m]
            print(k, 'num b', m.sum(), 'min', vals.min(), 'max', vals.max(),
                  'parity counts', Counter((vals % 2).tolist()), 'mod3', Counter((vals % 3).tolist()))
