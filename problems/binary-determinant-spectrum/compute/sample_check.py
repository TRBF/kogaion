"""Sanity check of the Gram enumeration against randomly sampled +-1 matrices.

Generates +-1 matrices R (order n) with |det R| >= T*2^(n-1) by hill climbing +
a random walk restricted to the region |det| >= threshold, computes G = R R^T,
and checks that some enumerated candidate has the same switching/permutation
invariants: v = |det R|/2^(n-1), smaller-parity-class size a, and tr(G^k), k=2..8
(tr G^k is invariant under G -> Q G Q^T for signed permutation matrices Q).
This is a heuristic consistency check (floating point is used only to guide the
walk; every accepted determinant is recomputed exactly with integer Bareiss).

usage: python sample_check.py n T seed nsamples candfile1 [candfile2 ...]
"""
import sys, random
import numpy as np


def exact_det(M):
    n = len(M)
    a = [list(map(int, r)) for r in M]
    prev, sign = 1, 1
    for k in range(n - 1):
        if a[k][k] == 0:
            sw = next((i for i in range(k + 1, n) if a[i][k] != 0), None)
            if sw is None:
                return 0
            a[k], a[sw] = a[sw], a[k]; sign = -sign
        for i in range(k + 1, n):
            for j in range(k + 1, n):
                a[i][j] = (a[k][k] * a[i][j] - a[i][k] * a[k][j]) // prev
        prev = a[k][k]
    return sign * a[n - 1][n - 1]


def invariants(G, n):
    G = np.array(G, dtype=np.int64)
    same = n % 4
    cls = [0 if (G[0, j] % 4 == same or j == 0) else 1 for j in range(n)]
    a = min(cls.count(0), cls.count(1))
    P = G.copy()
    tr = []
    for k in range(2, 9):
        P = P @ G
        tr.append(int(np.trace(P)))
    return (a,) + tuple(tr)


def load_cands(files, n):
    inv = {}
    for fn in files:
        for line in open(fn):
            if line.startswith("#"):
                continue
            p = list(map(int, line.split()))
            v = p[0]
            G = [[n if i == j else 0 for j in range(n)] for i in range(n)]
            t = 1
            for j in range(1, n):
                for i in range(j):
                    G[i][j] = G[j][i] = p[t]; t += 1
            inv.setdefault(v, set()).add(invariants(G, n))
    return inv


def main():
    n, T, seed, ns = map(int, sys.argv[1:5])
    files = sys.argv[5:]
    rng = random.Random(seed)
    unit = 2 ** (n - 1)
    thr = T * unit
    cand = load_cands(files, n)
    print("loaded candidate invariants for", len(cand), "values", flush=True)
    found = {}
    checked = 0
    bad = []
    R = None
    while checked < ns:
        if R is None:
            R = np.array([[rng.choice((-1, 1)) for _ in range(n)] for _ in range(n)])
            # hill climb
            d = abs(np.linalg.det(R))
            for it in range(4000):
                if d >= thr:
                    break
                i, j = rng.randrange(n), rng.randrange(n)
                R[i, j] *= -1
                d2 = abs(np.linalg.det(R))
                if d2 + 1e-6 >= d or rng.random() < 0.02:
                    d = d2
                else:
                    R[i, j] *= -1
            if d < thr:
                R = None
                continue
        # random walk step inside region
        i, j = rng.randrange(n), rng.randrange(n)
        R[i, j] *= -1
        if abs(np.linalg.det(R)) < thr - 0.5 * unit:
            R[i, j] *= -1
            if rng.random() < 0.01:
                R = None
            continue
        D = abs(exact_det(R.tolist()))
        if D < thr:
            R[i, j] *= -1
            continue
        assert D % unit == 0
        v = D // unit
        G = (R @ R.T).tolist()
        iv = invariants(G, n)
        ok = v in cand and iv in cand[v]
        checked += 1
        found[v] = found.get(v, 0) + 1
        if not ok:
            bad.append((v, R.tolist()))
            print("MISSING invariant for v=%d" % v, R.tolist(), flush=True)
    print("checked", checked, "samples; values:", dict(sorted(found.items())))
    print("missing:", len(bad))


if __name__ == "__main__":
    main()
