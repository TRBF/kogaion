#!/usr/bin/env python
"""Dump one exact-cover instance (double-coset method, random X) in dlx input format.
usage: dump_instance.py group.json a Horder Korder swapped seed out.txt [subgroup-index-H subgroup-index-K]"""
import json, sys, numpy as np
from factor import Group
gj, a, ho, ko, sw, seed, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6]), sys.argv[7]
D = json.loads(open(gj).read().replace("\\\n", "")); G = Group(D['gens'], D['degree']); n = G.n; b = n // a
if sw: a, b = b, a
H = [s for s in D['subgroups'] if s['order'] == ho][0] if ho > 1 else dict(order=1, gens=[])
K = [s for s in D['subgroups'] if s['order'] == ko][0] if ko > 1 else dict(order=1, gens=[])
N, lab = G.double_coset_labels(H['gens'], K['gens']); assert N * ho * ko == n
nx = a // ho; rng = np.random.default_rng(seed)
while True:
    X = [G.identity] + list(rng.choice(n, nx - 1, replace=False))
    if len(set(lab[X])) == nx: break
M = np.stack([lab[G.lookup(G.E[:, G.E[x][G.base]])] for x in X]); Ms = np.sort(M, axis=0)
cy = np.nonzero(np.all(Ms[1:] != Ms[:-1], axis=0))[0]
uniq = np.unique(Ms[:, cy].T, axis=0)
with open(out, 'w') as f:
    f.write(f"{N} {len(uniq)}\n")
    for r in uniq: f.write(" ".join(map(str, [len(r)] + list(r))) + "\n")
print(N, len(uniq), b // ko)
