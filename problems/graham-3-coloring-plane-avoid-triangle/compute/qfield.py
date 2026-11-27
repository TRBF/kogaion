"""Exact arithmetic in an imaginary quadratic field K = Q(sqrt(-d)), d>0 squarefree.
Element (a, b) with a, b Fractions represents a + b*sqrt(-d), embedded in C as
a + i*b*sqrt(d).  |x|^2 = a^2 + d b^2 (rational).  Every triangle with rational
squared side lengths, normalised to have one side 1, has its third vertex in
such a field.  Rotations of K (|u|=1) are u = alpha/conj(alpha).
"""
from fractions import Fraction as F
import math, itertools


class K:
    def __init__(self, d):
        self.d = d
        self.sd = math.sqrt(d)

    def el(self, a, b=0):
        return (F(a), F(b))

    def add(self, x, y):
        return (x[0] + y[0], x[1] + y[1])

    def sub(self, x, y):
        return (x[0] - y[0], x[1] - y[1])

    def mul(self, x, y):
        return (x[0] * y[0] - self.d * x[1] * y[1], x[0] * y[1] + x[1] * y[0])

    def conj(self, x):
        return (x[0], -x[1])

    def norm(self, x):
        return x[0] * x[0] + self.d * x[1] * x[1]

    def inv(self, x):
        n = self.norm(x)
        return (x[0] / n, -x[1] / n)

    def div(self, x, y):
        return self.mul(x, self.inv(y))

    def c(self, x):
        return complex(float(x[0]), float(x[1]) * self.sd)

    def integral_basis_elems(self, B):
        """alpha in O_K with N(alpha) <= B (nonzero)."""
        d = self.d
        out = []
        if (-d) % 4 == 1:  # O_K = Z[(1+sqrt(-d))/2]
            # alpha = (x + y sqrt(-d))/2 with x = y mod 2
            R = int(2 * math.sqrt(B)) + 2
            for x in range(-R, R + 1):
                for y in range(-R, R + 1):
                    if (x - y) % 2:
                        continue
                    a = (F(x, 2), F(y, 2))
                    n = self.norm(a)
                    if 0 < n <= B:
                        out.append(a)
        else:
            R = int(math.sqrt(B)) + 1
            for x in range(-R, R + 1):
                for y in range(-R, R + 1):
                    a = (F(x), F(y))
                    n = self.norm(a)
                    if 0 < n <= B:
                        out.append(a)
        return out

    def rotations(self, B):
        """Distinct unit-modulus elements alpha/conj(alpha), N(alpha) <= B."""
        S = {}
        for a in self.integral_basis_elems(B):
            u = self.div(a, self.conj(a))
            S[u] = None
        return list(S)


def tri_from_sides2(s1, s2):
    """Triangle with sides^2 = 1, s1, s2 (rationals): vertices 0, 1, z with
    |z|^2 = s1, |1-z|^2 = s2. Returns (d, (a,b)) with z = a + b sqrt(-d),
    i.e. Re z = a, Im z = b sqrt(d)."""
    s1 = F(s1); s2 = F(s2)
    a = (1 + s1 - s2) / 2
    h2 = s1 - a * a  # = b^2 d
    if h2 < 0:
        raise ValueError('not a triangle')
    if h2 == 0:
        return None, (a, F(0))
    # write h2 = (p/q) ; choose d squarefree part of p*q, b = sqrt(h2/d)
    p, q = h2.numerator, h2.denominator
    m = p * q
    # squarefree part
    d = 1; r = m; f = 2; sq = 1
    while f * f <= r:
        while r % (f * f) == 0:
            r //= f * f; sq *= f
        if r % f == 0:
            d *= f; r //= f
        f += 1
    d *= r
    # m = d * sq^2  ; h2 = m/q^2 -> b^2 d = d sq^2/q^2 -> b = sq/q
    b = F(sq, q)
    return d, (a, b)
