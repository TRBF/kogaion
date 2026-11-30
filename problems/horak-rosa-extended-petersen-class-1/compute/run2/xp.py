"""Core definitions for XP(2n,S), n=4k+1, S a k-subset of {1..2k}.

Vertex encoding: (x,layer) with x in Z_n, layer in {1,2}  ->  integer x + n*(layer-1).
CANONICAL EDGE ORDER (also used by the certificate files; the independent verifier
re-implements it from this description):
    for x = 0..n-1:
        for d in sorted(S):     edge (x,1)-(x+d mod n,1)
        for d in sorted(Sbar):  edge (x,2)-(x+d mod n,2)
        edge (x,1)-(x,2)
Each of the n(2k+1) edges appears exactly once (d ranges over distances 1..2k < n/2).
Colours are 0..2k, written as single characters of ALPH.
"""
import itertools
from math import gcd
ALPH = "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"

def dist(x, n):
    x %= n
    return min(x, n - x)

def group(k):
    """Multipliers a in Z_n^*, one per {a,-a} class (a in 1..2k)."""
    n = 4 * k + 1
    return [a for a in range(1, 2 * k + 1) if gcd(a, n) == 1]

def canon(S, k):
    n = 4 * k + 1
    full = frozenset(range(1, 2 * k + 1))
    best = None
    for a in group(k):
        T = frozenset(dist(a * s, n) for s in S)
        for U in (T, full - T):
            t = tuple(sorted(U))
            if best is None or t < best:
                best = t
    return best

def orbits(k):
    reps = {}
    for S in itertools.combinations(range(1, 2 * k + 1), k):
        c = canon(S, k)
        reps[c] = reps.get(c, 0) + 1
    return reps

def edges(k, S):
    n = 4 * k + 1
    S = sorted(S)
    Sb = sorted(set(range(1, 2 * k + 1)) - set(S))
    E = []
    for x in range(n):
        for d in S:
            E.append((x, (x + d) % n))
        for d in Sb:
            E.append((n + x, n + (x + d) % n))
        E.append((x, n + x))
    return E
