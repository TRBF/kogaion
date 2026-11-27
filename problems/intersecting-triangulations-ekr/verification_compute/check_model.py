"""Decode a SAT model (solver stdout 'v ...' lines) for make_cnf.py CNF; brute-force check the family:
pairwise sharing a diagonal, size >= K, and (if noear) not contained in any ear-star."""
import sys, graph
N, K, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]; noear = "noear" in sys.argv[4:]
T, D, idx, M = graph.load(N); n = len(T)
lits = [int(x) for l in open(out) if l.startswith("v ") for x in l.split()[1:]]
F = [T[v-1] for v in lits if 0 < v <= n]
assert len(F) >= K, len(F)
S = [set(t) for t in F]
assert all(S[i] & S[j] for i in range(len(S)) for j in range(i+1, len(S)))
common = set.intersection(*S)
if noear:
    for i in range(N): assert tuple(sorted((i, (i+2) % N))) not in common
print(f"N={N}: model gives intersecting family of size {len(F)} >= {K}; common diagonals {sorted(common)}; noear={noear} OK")
