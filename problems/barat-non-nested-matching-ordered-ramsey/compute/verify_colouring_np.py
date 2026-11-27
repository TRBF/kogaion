"""Vectorised version of verify_colouring.py (same definition-level brute force, numpy): all 2n-subsets x all
perfect matchings of positions 0..2n-1 that have no nested pair (filtered from ALL perfect matchings by the definition).
usage: python verify_colouring_np.py file.json"""
import sys, json, itertools
import numpy as np
d = json.load(open(sys.argv[1])); n, m = d['n'], d['m']
C = np.zeros((m+1, m+1), dtype=np.int8)
for i, j in d['colouring_blue_edges']: C[i, j] = C[j, i] = 1
def perfect_matchings(pts):
    if not pts: yield []; return
    a = pts[0]
    for k in range(1, len(pts)):
        for pm in perfect_matchings(pts[1:k] + pts[k+1:]): yield [(a, pts[k])] + pm
nested = lambda e, f: (e[0] < f[0] < f[1] < e[1]) or (f[0] < e[0] < e[1] < f[1])
P = [pm for pm in perfect_matchings(list(range(2*n))) if not any(nested(e, f) for e, f in itertools.combinations(pm, 2))]
S = np.array(list(itertools.combinations(range(1, m+1), 2*n)), dtype=np.int16)
bad = 0
for pm in P:
    cols = np.stack([C[S[:, a], S[:, b]] for a, b in pm], axis=1)
    s = cols.sum(axis=1)
    mono = np.nonzero((s == 0) | (s == n))[0]
    if len(mono):
        r = mono[0]; print('MONO', [(int(S[r, a]), int(S[r, b])) for a, b in pm]); sys.exit(1)
print(f'OK: n={n} m={m}: no monochromatic non-nested {n}-matching among {len(S)}*{len(P)} candidates')
