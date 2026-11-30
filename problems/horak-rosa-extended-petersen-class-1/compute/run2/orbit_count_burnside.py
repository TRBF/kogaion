"""Independent orbit count by Burnside's lemma for the group
G = (Z_n^*/{+-1}) x Z_2 acting on k-subsets S of {1..2k} by S -> a*S (distances) and
S -> complement(a*S).  Compares with the explicit enumeration in xp.orbits.
"""
import sys
from math import gcd, comb
from xp import orbits
def cycles(perm):
    seen = set(); L = []
    for s in perm:
        if s in seen: continue
        c = 0; t = s
        while t not in seen:
            seen.add(t); t = perm[t]; c += 1
        L.append(c)
    return L
def fixed_count(L, k, comp):
    if comp:  # need pi(S) = complement(S): every cycle even length, 2 choices each
        return 0 if any(c % 2 for c in L) else 2 ** len(L)
    # subsets that are unions of cycles with total size k
    ways = [1] + [0] * k
    for c in L:
        for s in range(k, c - 1, -1):
            ways[s] += ways[s - c]
    return ways[k]
for k in map(int, sys.argv[1:]):
    n = 4 * k + 1
    G = [a for a in range(1, 2 * k + 1) if gcd(a, n) == 1]
    tot = 0
    for a in G:
        perm = {d: min(a * d % n, n - a * d % n) for d in range(1, 2 * k + 1)}
        L = cycles(perm)
        tot += fixed_count(L, k, False) + fixed_count(L, k, True)
    assert tot % (2 * len(G)) == 0
    b = tot // (2 * len(G))
    e = len(orbits(k)) if k <= 11 else None
    print(f"k={k} n={n} |G|={2*len(G)} subsets={comb(2*k,k)} orbits_burnside={b} orbits_enum={e}")
