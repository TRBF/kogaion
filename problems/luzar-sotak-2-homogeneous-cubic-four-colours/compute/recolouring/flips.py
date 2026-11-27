#!/usr/bin/env python3
"""Flip graph on admissible types: types s, s' adjacent iff they differ at exactly one vertex
(a 'single flip': s(v) := another neighbour). For every graph on n vertices with a BAD type
(chi(H_s) >= 5): is every bad type connected (within admissible types) to a good type (chi <= 4),
and at what flip distance?  Usage: flips.py n
"""
import sys
from collections import Counter, deque
from stuck import graphs
from typegraph import types

n = int(sys.argv[1])
dist = Counter(); comp_stats = Counter()
for g6, adj in graphs(n):
    T = types(n, adj)
    if not any(t[2] >= 5 for t in T): continue
    S = {t[0]: t[2] for t in T}
    def nbrs(s):
        for v in range(n):
            for u in adj[v]:
                if u != s[v]:
                    s2 = s[:v] + (u,) + s[v + 1:]
                    if s2 in S: yield s2
    # multi-source BFS from good types
    D = {s: 0 for s in S if S[s] <= 4}
    q = deque(D)
    while q:
        x = q.popleft()
        for y in nbrs(x):
            if y not in D: D[y] = D[x] + 1; q.append(y)
    for s in S:
        if S[s] >= 5: dist[D.get(s, 'unreachable')] += 1
    # isolated admissible types
    comp_stats['isolated bad types'] += sum(1 for s in S if S[s] >= 5 and not any(True for _ in nbrs(s)))
print("n", n, "flip distance from bad type to nearest good type:", dict(dist), dict(comp_stats))
