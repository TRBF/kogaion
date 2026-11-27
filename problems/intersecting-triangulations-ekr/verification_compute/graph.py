"""Load tri_N*.txt (from enum_tri.py), build diagonal bitmasks, Kneser (disjointness) adjacency, dihedral action."""
import numpy as np
def load(N):
    T = [tuple(tuple(map(int, d.split("-"))) for d in line.split()) for line in open(f"tri_N{N}.txt")]
    D = sorted({d for t in T for d in t}); idx = {d: k for k, d in enumerate(D)}
    assert len(D) == N*(N-3)//2
    M = np.array([sum(1 << idx[d] for d in t) for t in T], dtype=np.uint64)
    return T, D, idx, M
def kneser_adj(M):
    n = len(M); A = np.zeros((n, n), dtype=bool)
    for i in range(n): A[i] = (M[i] & M) == 0
    return A
def dihedral_vertex_perms(N, T):
    pos = {frozenset(t): k for k, t in enumerate(T)}; perms = []
    for r in range(N):
        for s in (1, -1):
            f = lambda v: (s*v + r) % N
            perms.append(np.array([pos[frozenset(tuple(sorted((f(a), f(b)))) for a, b in t)] for t in T]))
    return perms
