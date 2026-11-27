"""Numerical sanity check of the key lemma:
   for a 2-colouring C of Z^d with axis-sensitivity r, every unit-cube mixed difference
   d_S C(x) = sum_{eps in {0,1}^S} (-1)^{|S|-|eps|} C(x+eps) vanishes when |S| > r^2   (Huang),
   hence g(y) = C(sum y_i k_i e_i) has degree <= r^2.
We test on (a) Boppana/domotorp slice colourings (d = 2n^2 - n, r = n), evaluated on a window,
(b) random colourings (where the lemma's hypothesis fails, to see the check is non-vacuous).
"""
import itertools, numpy as np, sys


def boppana(n, val=3):
    """Returns colour function on integer arrays (shape (...,d)), d = n(2n-1)."""
    m = 2 * n - 1
    d = n * m

    def idx(a, b):
        return a * m + (b % m)

    def C(X):
        blue = np.zeros(X.shape[:-1], dtype=bool)
        for a in range(n):
            for b in range(m):
                cond = X[..., idx(a, b)] == val
                for t in range(1, n):
                    cond &= X[..., idx(a, b + t)] == 0
                blue |= cond
        return blue.astype(np.int8)
    return d, C


def window_grid(d, lo, hi):
    ax = np.arange(lo, hi + 1)
    G = np.stack(np.meshgrid(*([ax] * d), indexing='ij'), axis=-1)
    return G


def axis_sens(A):
    """A: colour array on a box; returns max axis-sensitivity over interior points."""
    d = A.ndim
    inner = tuple(slice(1, -1) for _ in range(d))
    r = np.zeros(A[inner].shape, dtype=np.int16)
    s = np.zeros(A[inner].shape, dtype=np.int16)
    for i in range(d):
        sl_p = [slice(1, -1)] * d; sl_p[i] = slice(2, None)
        sl_m = [slice(1, -1)] * d; sl_m[i] = slice(0, -2)
        dp = A[tuple(sl_p)] != A[inner]
        dm = A[tuple(sl_m)] != A[inner]
        r += (dp | dm)
        s += dp.astype(np.int16) + dm
    return int(r.max()), int(s.max())


def max_mixed_order(A):
    """Largest |S| such that the unit-cube mixed difference d_S A is nonzero somewhere in the box."""
    d = A.ndim
    best = 0
    Ai = A.astype(np.int32)
    for k in range(d, 0, -1):
        for S in itertools.combinations(range(d), k):
            D = Ai
            for i in S:
                D = np.diff(D, axis=i)
            if np.any(D != 0):
                return k, S
    return 0, ()


def multilinear_degree(vals, d):
    """vals: dict y(tuple)->0/1 on {0,1}^d. Return degree via Moebius."""
    deg = 0
    for T in itertools.product((0, 1), repeat=d):
        sT = sum(T)
        if sT <= deg:
            continue
        coef = 0
        sub = [i for i in range(d) if T[i]]
        for U in itertools.product((0, 1), repeat=len(sub)):
            y = [0] * d
            for j, u in zip(sub, U):
                y[j] = u
            coef += (-1) ** (sT - sum(U)) * vals[tuple(y)]
        if coef != 0:
            deg = sT
    return deg


if __name__ == '__main__':
    # (a) Boppana n=2 -> d=6, r=2
    d, C = boppana(2)
    G = window_grid(d, -1, 5)
    A = C(G)
    print('Boppana n=2: d=', d, 'window [-1,5]^6; (r,s) on interior =', axis_sens(A))
    print('  max order of nonzero unit mixed difference =', max_mixed_order(A), ' (Huang bound r^2 = 4)')
    vals = {}
    for y in itertools.product((0, 1), repeat=d):
        x = np.array([3 * t for t in y])
        vals[y] = int(C(x[None, :])[0])
    print('  g(0)=', vals[(0,) * d], ' g(e_i)=', [vals[tuple(int(j == i) for j in range(d))] for i in range(d)])
    print('  deg g =', multilinear_degree(vals, d), ' ; NS bound needs d <= 2 deg^2 =', 2 * multilinear_degree(vals, d) ** 2)
    # (b) random colouring in d=4 on small box (hypothesis fails)
    rng = np.random.default_rng(0)
    A = rng.integers(0, 2, size=(5,) * 4).astype(np.int8)
    print('random d=4: (r,s)=', axis_sens(A), ' max mixed order', max_mixed_order(A)[0])
