"""Exact arithmetic in a multiquadratic CM field K = Q(sqrt(n1), ..., sqrt(nk))
(n_i squarefree integers, at least one negative so K is not real).
Element: tuple of 2^k Fractions, coefficient of prod_{i in S} sqrt(n_i) at
index bitmask S.  Complex embedding: sqrt(n) -> i*sqrt(|n|) for n<0.
Complex conjugation: sqrt(n) -> -sqrt(n) for n<0 (product basis elems get the
sign (-1)^{#negative factors}).
"""
from fractions import Fraction as F
import math, cmath


class MQ:
    def __init__(self, ns):
        self.ns = list(ns)
        self.k = len(ns)
        self.D = 1 << self.k
        self.basis_c = []
        self.conj_sign = []
        for S in range(self.D):
            v = complex(1)
            neg = 0
            for i, n in enumerate(ns):
                if S >> i & 1:
                    v *= cmath.sqrt(n)
                    if n < 0:
                        neg += 1
            self.basis_c.append(v)
            self.conj_sign.append(-1 if neg % 2 else 1)
        # product table: basis S * basis T = coef * basis (S^T), coef = prod_{i in S&T} n_i
        self.ptab = [[1] * self.D for _ in range(self.D)]
        for S in range(self.D):
            for T in range(self.D):
                c = 1
                for i, n in enumerate(ns):
                    if (S & T) >> i & 1:
                        c *= n
                self.ptab[S][T] = c

    def zero(self):
        return tuple([F(0)] * self.D)

    def one(self):
        return tuple([F(1)] + [F(0)] * (self.D - 1))

    def sqrt_of(self, n):
        i = self.ns.index(n)
        v = [F(0)] * self.D; v[1 << i] = F(1); return tuple(v)

    def lin(self, *pairs):
        """sum of coef*elem"""
        v = [F(0)] * self.D
        for c, e in pairs:
            for i in range(self.D):
                v[i] += F(c) * e[i]
        return tuple(v)

    def add(self, x, y):
        return tuple(a + b for a, b in zip(x, y))

    def sub(self, x, y):
        return tuple(a - b for a, b in zip(x, y))

    def mul(self, x, y):
        out = [F(0)] * self.D
        for S in range(self.D):
            if x[S] == 0:
                continue
            for T in range(self.D):
                if y[T] == 0:
                    continue
                out[S ^ T] += x[S] * y[T] * self.ptab[S][T]
        return tuple(out)

    def conj(self, x):
        return tuple(c * s for c, s in zip(x, self.conj_sign))

    def norm2(self, x):
        """|x|^2 = x * conj(x) (an element of the real subfield)"""
        return self.mul(x, self.conj(x))

    def inv(self, x):
        # x^{-1} = prod over nontrivial Galois conjugates / Norm ; do generic via
        # repeated conjugation by each generator sign flip
        num = self.one()
        y = x
        for i in range(self.k):
            yc = tuple(c * (-1 if (S >> i & 1) else 1) for S, c in enumerate(y))
            num = self.mul(num, yc)
            y = self.mul(y, yc)
        # now y is rational
        r = y[0]
        assert all(c == 0 for c in y[1:]), y
        return tuple(c / r for c in num)

    def div(self, x, y):
        return self.mul(x, self.inv(y))

    def c(self, x):
        return sum(float(a) * b for a, b in zip(x, self.basis_c))
