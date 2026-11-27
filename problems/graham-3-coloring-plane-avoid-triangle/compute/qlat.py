"""Scaled-triangle copies inside the lattice O_K, K = Q(sqrt(-d)), d = 3 mod 4
(O_K = Z[w], w = (1+sqrt(-d))/2), all exact integer arithmetic.

T = (0, 1, z), z = a + b sqrt(-d) (a, b rationals).  For a norm n, the copies of
sqrt(n)*T in O_K are exactly  x + g*{0, 1, z'}  with g in O_K, N(g) = n,
z' in {z, conj z}, and g*z' in O_K.  (g is the image of the unit side.)

Elements of O_K: integer pairs (x, y) <-> x + y w.  w^2 = w - (1+d)/4.
"""
import numpy as np, math, itertools
from fractions import Fraction as F


class OK:
    def __init__(self, d):
        assert d % 4 == 3
        self.d = d
        self.c = (1 + d) // 4  # w^2 = w - c
        self.wc = complex(0.5, math.sqrt(d) / 2)

    def mul(self, p, q):
        x1, y1 = p; x2, y2 = q
        # (x1 + y1 w)(x2 + y2 w) = x1x2 + (x1y2+x2y1) w + y1y2 (w - c)
        return (x1 * x2 - self.c * y1 * y2, x1 * y2 + x2 * y1 + y1 * y2)

    def norm(self, p):
        x, y = p
        return x * x + x * y + self.c * y * y

    def conj(self, p):
        # conj w = 1 - w
        x, y = p
        return (x + y, -y)

    def emb(self, p):
        return p[0] + p[1] * self.wc

    def from_ab(self, a, b):
        """a + b sqrt(-d) = a + b(2w - 1) = (a - b) + 2b w ; returns Fraction pair"""
        a = F(a); b = F(b)
        return (a - b, 2 * b)

    def mulF(self, p, q):
        x1, y1 = p; x2, y2 = q
        return (x1 * x2 - self.c * y1 * y2, x1 * y2 + x2 * y1 + y1 * y2)

    def elements_of_norm(self, n):
        out = []
        # x^2 + xy + c y^2 = n  ; 4n = (2x+y)^2 + d y^2
        ymax = int(math.isqrt(4 * n // self.d)) + 1
        for y in range(-ymax, ymax + 1):
            r = 4 * n - self.d * y * y
            if r < 0:
                continue
            s = math.isqrt(r)
            if s * s != r:
                continue
            for t in {s, -s}:
                if (t - y) % 2 == 0:
                    out.append(((t - y) // 2, y))
        return sorted(set(out))


def gens(Ok, z, n):
    """List of (g, g*z') integer pairs for N(g)=n, z' in {z, conj z}, g z' in O_K."""
    zz = [z, Ok.conj(z)]
    out = set()
    for g in Ok.elements_of_norm(n):
        gF = (F(g[0]), F(g[1]))
        for w in zz:
            h = Ok.mulF(gF, w)
            if h[0].denominator == 1 and h[1].denominator == 1:
                out.add((g, (int(h[0]), int(h[1]))))
    return sorted(out)


def periodic_test(G, m, k=3, timeout=60):
    """3-colourings of O_K constant mod m O_K (torus (Z/m)^2)."""
    from core import solve
    N = m * m
    idx = lambda x, y: (x % m) * m + (y % m)
    X, Y = np.meshgrid(np.arange(m), np.arange(m), indexing='ij')
    X = X.ravel(); Y = Y.ravel()
    a = idx(X, Y)
    E = []
    for g, h in G:
        b = idx(X + g[0], Y + g[1]); c = idx(X + h[0], Y + h[1])
        E.append(np.c_[a, b, c])
    E = np.vstack(E)
    if np.any((E[:, 0] == E[:, 1]) & (E[:, 1] == E[:, 2])):
        return 'UNSAT(collapse)'
    E = np.unique(np.sort(E, axis=1), axis=0)
    st, _ = solve(N, E, k, timeout=timeout)
    return st


def patch(Ok, G, R):
    """Points of O_K within distance R of 0 (embedding), and copies inside."""
    ymax = int(R / (math.sqrt(Ok.d) / 2)) + 1
    pts = []
    for y in range(-ymax, ymax + 1):
        # |x + y w|^2 <= R^2 ; real part x + y/2
        im = y * math.sqrt(Ok.d) / 2
        if abs(im) > R:
            continue
        rr = math.sqrt(R * R - im * im)
        for x in range(int(math.floor(-rr - y / 2)) - 1, int(math.ceil(rr - y / 2)) + 2):
            if abs(Ok.emb((x, y))) <= R:
                pts.append((x, y))
    index = {p: i for i, p in enumerate(pts)}
    E = set()
    for i, p in enumerate(pts):
        for g, h in G:
            j = index.get((p[0] + g[0], p[1] + g[1]))
            if j is None:
                continue
            k = index.get((p[0] + h[0], p[1] + h[1]))
            if k is None:
                continue
            E.add(tuple(sorted((i, j, k))))
    return pts, np.array(sorted(E), dtype=np.int64).reshape(-1, 3)
