#!/usr/bin/env python3
"""Independent check of a SAT model: decode colours from the cadical .sol and verify directly
(no reuse of the encoder) that every cascade {a,2a,...,ka} (k=min(n,N//a)) of n-smooth ints <= N is rainbow.
Saves the colouring as gzipped JSON."""
import sys, json, gzip
n, N, mapf, solf = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3], sys.argv[4]
S = [int(l) for l in open(mapf)]
pos = set()
for l in open(solf):
    if l.startswith('v'):
        pos.update(int(t) for t in l.split()[1:] if int(t) > 0)
col = {}
for i, v in enumerate(S):
    cs = [c for c in range(n) if i*n + c + 1 in pos]
    assert cs, f"vertex {v} uncoloured"
    col[v] = cs[0]
bad = 0; nc = 0
for a in S:
    k = min(n, N//a)
    if k < 2: continue
    nc += 1
    cols = [col[a*j] for j in range(1, k+1)]
    if len(set(cols)) != k: bad += 1
print(f"check n={n} N={N}: vertices={len(S)} cascades_checked={nc} violations={bad}")
with gzip.open(solf.replace('.sol', '.colouring.json.gz'), 'wt') as f:
    json.dump({'n': n, 'N': N, 'colour': {str(k): v+1 for k, v in col.items()}}, f)
