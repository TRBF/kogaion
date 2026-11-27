#!/usr/bin/env python3
"""Independent check of a model for gen_table.py: V from .map, colours decoded from the .sol;
verifies properness of the induced subgraph of B_n on V directly from the definition
(x ~ y iff max(x,y)/gcd(x,y) <= n), by brute force over all pairs."""
import sys, json, gzip
from math import gcd
n, mapf, solf = int(sys.argv[1]), sys.argv[2], sys.argv[3]
V = [int(l) for l in open(mapf)]
pos = set()
for l in open(solf):
    if l.startswith('v'): pos.update(int(t) for t in l.split()[1:] if int(t) > 0)
col = {}
for i, v in enumerate(V):
    cs = [c for c in range(n) if i*n+c+1 in pos]; assert cs; col[v] = cs[0]
bad = 0; edges = 0
for i in range(len(V)):
    x = V[i]
    for j in range(i+1, len(V)):
        y = V[j]
        if max(x, y)//gcd(x, y) <= n:
            edges += 1
            if col[x] == col[y]: bad += 1
print(f"check table n={n} |V|={len(V)} edges={edges} monochromatic_edges={bad}")
json.dump({'n': n, 'colour': {str(k): v+1 for k, v in col.items()}}, gzip.open(solf.replace('.sol', '.colouring.json.gz'), 'wt'))
