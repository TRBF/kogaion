"""Enumerate triangulations of a convex N-gon (vertices 0..N-1) as bitmasks over diagonals."""
from functools import lru_cache
from math import comb

def catalan(n): return comb(2*n, n)//(n+1)

def diagonals(N):
    return [(i, j) for i in range(N) for j in range(i+2, N) if not (i == 0 and j == N-1)]

def triangulations(N):
    D = diagonals(N); idx = {d: k for k, d in enumerate(D)}
    @lru_cache(None)
    def tri(i, j):  # triangulations of polygon i..j (j-i>=1), returns list of frozensets of chords (a,b)
        if j - i < 2: return [frozenset()]
        out = []
        for k in range(i+1, j):
            extra = set()
            if k - i >= 2: extra.add((i, k))
            if j - k >= 2: extra.add((k, j))
            for L in tri(i, k):
                for R in tri(k, j):
                    out.append(L | R | frozenset(extra))
        return out
    T = tri(0, N-1)
    masks = []
    for t in T:
        assert len(t) == N-3
        m = 0
        for d in t: m |= 1 << idx[d]
        masks.append(m)
    masks = sorted(set(masks))
    assert len(masks) == catalan(N-2), (len(masks), catalan(N-2))
    return D, masks

def ears(N):
    D = diagonals(N); idx = {d: k for k, d in enumerate(D)}
    out = []
    for i in range(N):
        a, b = sorted((i, (i+2) % N)); out.append(idx[(a, b)])
    return out

def dihedral_perms(N):
    """Permutations of diagonal indices induced by D_N (order 2N)."""
    D = diagonals(N); idx = {d: k for k, d in enumerate(D)}
    perms = []
    for r in range(N):
        for s in (1, -1):
            f = lambda v: (s*v + r) % N
            perms.append([idx[tuple(sorted((f(a), f(b))))] for (a, b) in D])
    return perms

def apply(perm, m):
    out = 0
    while m:
        b = m & -m; k = b.bit_length()-1; out |= 1 << perm[k]; m ^= b
    return out
