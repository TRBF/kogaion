"""INDEPENDENT verifier (does not import xp.py / solve.py).

usage: verify_independent.py K [NSAMPLE_ISO]
Checks for certs/k{K}.txt:
 1. For each line "S colours": rebuild XP(2n,S) from the literal definition
    (pairs {x_1,y_1} with d(x,y) in S, {x_2,y_2} with d(x,y) in Sbar, spokes {x_1,x_2}),
    with d(x,y)=min(|x-y|, n-|x-y|), as a set of frozensets of (x,layer) labels.
    Decode the colour string along the documented canonical edge order, check the decoded
    edge list is exactly the edge set (no repeats, nothing missing), colours lie in 0..2k,
    and at every vertex the 2k+1 incident edges carry 2k+1 distinct colours.
 2. Coverage: every k-subset T of {1..2k} is carried to some certified S by T -> a*T or
    T -> complement(a*T) (a a unit mod n); for NSAMPLE_ISO random T (all T if k<=7) the
    corresponding vertex map (x,l) -> (a*x mod n, l or 3-l) is checked edge-by-edge to be an
    isomorphism XP(2n,T) -> XP(2n,S).
"""
import sys, itertools, random, gzip, os
from math import gcd, comb
CH = "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"

def graph(k, S):
    n = 4 * k + 1; S = set(S); Sb = set(range(1, 2 * k + 1)) - S
    E = set()
    for x in range(n):
        for y in range(x + 1, n):
            d = min(y - x, n - (y - x))
            if d in S: E.add(frozenset([(x, 1), (y, 1)]))
            if d in Sb: E.add(frozenset([(x, 2), (y, 2)]))
        E.add(frozenset([(x, 1), (x, 2)]))
    return E

def decode_order(k, S):
    n = 4 * k + 1; S = sorted(S); Sb = [d for d in range(1, 2 * k + 1) if d not in S]
    out = []
    for x in range(n):
        out += [frozenset([(x, 1), ((x + d) % n, 1)]) for d in S]
        out += [frozenset([(x, 2), ((x + d) % n, 2)]) for d in Sb]
        out.append(frozenset([(x, 1), (x, 2)]))
    return out

def check_line(k, S, s):
    n = 4 * k + 1; D = 2 * k + 1
    G = graph(k, S)
    assert len(G) == n * D, "edge count"
    order = decode_order(k, S)
    assert len(s) == len(order), "certificate length"
    assert len(set(order)) == len(order) and set(order) == G, "edge order != edge set"
    seen = {}
    for e, ch in zip(order, s):
        c = CH.index(ch)
        assert 0 <= c < D
        for v in e:
            seen.setdefault(v, set())
            assert c not in seen[v], f"colour clash at {v}"
            seen[v].add(c)
    assert len(seen) == 2 * n and all(len(cs) == D for cs in seen.values())

def main():
    k = int(sys.argv[1]); ns = int(sys.argv[2]) if len(sys.argv) > 2 else 300
    n = 4 * k + 1
    certs = {}
    fn = f'certs/k{k}.txt'
    fh = open(fn) if os.path.exists(fn) else gzip.open(fn + '.gz', 'rt')  # k>=11 certs are stored gzipped
    for line in fh:
        a, b = line.split()
        S = tuple(int(t) for t in a.split(','))
        assert len(S) == k and len(set(S)) == k and all(1 <= t <= 2 * k for t in S)
        check_line(k, S, b)
        certs[S] = b
    units = [a for a in range(1, n) if gcd(a, n) == 1]
    full = set(range(1, 2 * k + 1))
    allT = list(itertools.combinations(range(1, 2 * k + 1), k))
    witness = {}
    for T in allT:
        w = None
        for a in units:
            aT = {min(a * t % n, n - a * t % n) for t in T}
            for comp in (0, 1):
                U = tuple(sorted(full - aT if comp else aT))
                if U in certs: w = (a, comp, U); break
            if w: break
        assert w is not None, f"uncovered {T}"
        witness[T] = w
    sample = allT if k <= 7 else random.Random(k).sample(allT, min(ns, len(allT)))
    for T in sample:
        a, comp, U = witness[T]
        f = lambda v: (a * v[0] % n, (3 - v[1]) if comp else v[1])
        GT, GU = graph(k, T), graph(k, U)
        assert {frozenset(map(f, e)) for e in GT} == GU
    print(f"k={k}: {len(certs)} certified representatives, all colourings proper (2k+1={2*k+1} colours); "
          f"all {len(allT)}=C({2*k},{k}) subsets covered; isomorphism maps checked explicitly for {len(sample)} subsets. OK")

main()
