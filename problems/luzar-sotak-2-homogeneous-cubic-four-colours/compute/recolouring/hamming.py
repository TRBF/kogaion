#!/usr/bin/env python3
"""For each bad admissible type (chi(H_s) >= 5), the minimum Hamming distance (#vertices whose single changes)
to a good admissible type (chi(H_s') <= 4).  Usage: hamming.py n"""
import sys
from collections import Counter
from stuck import graphs
from typegraph import types
n = int(sys.argv[1]); H = Counter(); per_graph = []
for g6, adj in graphs(n):
    T = types(n, adj)
    bad = [t[0] for t in T if t[2] >= 5]; good = [t[0] for t in T if t[2] <= 4]
    if not bad: continue
    ds = [min(sum(a != b for a, b in zip(s, g)) for g in good) for s in bad]
    H.update(ds); per_graph.append((g6, max(ds)))
print("n", n, "min Hamming distance bad->good type:", dict(sorted(H.items())), "max per graph:", Counter(d for _, d in per_graph))
