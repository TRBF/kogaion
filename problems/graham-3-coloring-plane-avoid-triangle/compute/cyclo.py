"""Cyclotomic lattices R = Z[zeta_n] (power basis, exact integer vectors).

Copies of T = (0,1,z), z in R, inside R are exactly a + u*{0,1,w} with u a root
of unity in R (a unit-modulus algebraic integer in a CM abelian field is a root
of unity) and w in {z, conj z}.  So H_T(R) is a Cayley hypergraph.

periodic_test(n, z, m): is there a 3-colouring of R constant on cosets of mR
(i.e. a colouring of the finite group R/mR = (Z/m)^phi) without monochromatic
copies?  If SAT, H_T(R) is 3-colourable (so no finite subset of R is a
counterexample).  If UNSAT for every m tried, that is only evidence.
"""
import numpy as np, itertools, math, sys, time
from sympy import cyclotomic_poly, Symbol, Poly, totient
from core import solve


def setup(n):
    x = Symbol('x')
    phi = int(totient(n))
    coeffs = Poly(cyclotomic_poly(n, x), x).all_coeffs()[::-1]  # c0..c_phi (monic)
    # companion matrix: multiplication by zeta on basis 1..zeta^{phi-1}
    M = np.zeros((phi, phi), dtype=np.int64)
    for i in range(phi - 1):
        M[i + 1, i] = 1
    M[:, phi - 1] = [-int(c) for c in coeffs[:phi]]
    zeta = np.exp(2j * np.pi / n)
    emb = np.array([zeta ** k for k in range(phi)])
    return phi, M, emb


def zeta_pow(n, M, phi, k):
    v = np.zeros(phi, dtype=np.int64); v[0] = 1
    for _ in range(k % n):
        v = M @ v
    return v


def mul_matrix(M, v):
    """Matrix of multiplication by element v (vector) : sum v_k M^k."""
    phi = len(v)
    A = np.zeros((phi, phi), dtype=np.int64)
    P = np.eye(phi, dtype=np.int64)
    for k in range(phi):
        A += v[k] * P
        P = M @ P
    return A


def conj_vec(n, M, phi, v):
    # conj(zeta^k) = zeta^{-k} = zeta^{n-k}
    out = np.zeros(phi, dtype=np.int64)
    for k in range(phi):
        if v[k]:
            out += v[k] * zeta_pow(n, M, phi, n - k)
    return out


def units(n, M, phi):
    N = n if n % 2 == 0 else 2 * n
    us = []
    for k in range(N):
        v = zeta_pow(n, M, phi, k) if n % 2 == 0 else (
            zeta_pow(n, M, phi, k // 2) * (1 if k % 2 == 0 else -1))
        us.append(v)
    # dedupe
    S = {tuple(u) for u in us}
    return [np.array(u) for u in S]


def generators(n, z):
    """Return list of (u, u*w) vectors for all units u and w in {z, conj z}."""
    phi, M, emb = setup(n)
    z = np.array(z, dtype=np.int64)
    zc = conj_vec(n, M, phi, z)
    gens = set()
    for u in units(n, M, phi):
        A = mul_matrix(M, u)
        for w in (z, zc):
            gens.add((tuple(u), tuple(A @ w)))
    return phi, M, emb, [(np.array(a), np.array(b)) for a, b in gens]


def periodic_test(n, z, m, k=3, timeout=60):
    phi, M, emb, gens = generators(n, z)
    N = m ** phi
    if N > 400000:
        return 'TOOBIG', N
    # index of vector mod m
    pw = m ** np.arange(phi)
    allv = np.array(list(itertools.product(range(m), repeat=phi)))[:, ::-1]  # digit i -> coord i
    idx_all = (allv % m) @ pw
    order = np.argsort(idx_all)
    allv = allv[order]
    edges = []
    for (u, uw) in gens:
        b = ((allv + u) % m) @ pw
        c = ((allv + uw) % m) @ pw
        a = np.arange(N)
        edges.append(np.c_[a, b, c])
    E = np.vstack(edges)
    # if any edge collapses to a single class -> immediately UNSAT
    if np.any((E[:, 0] == E[:, 1]) & (E[:, 1] == E[:, 2])):
        return 'UNSAT(collapse)', N
    E = np.unique(np.sort(E, axis=1), axis=0)
    st, col = solve(N, E, k, timeout=timeout)
    return st, N


def shape(n, z):
    phi, M, emb = setup(n)
    zc = complex(np.dot(z, emb))
    s = sorted([1.0, abs(zc), abs(1 - zc)])
    return [x / s[2] for x in s], zc
