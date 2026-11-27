"""
Computer-assisted proof for small n, valid for ALL finite abelian groups of odd order.

For A = {a_1..a_n} in an odd-order abelian group G, let P_A = { r in Z^n : sum r_i a_i = 0 }.
P_A is closed under Z[1/2]-span (if 2^k r in span_Z(P_A) then 2^k (sum r_i a_i)=0 => sum r_i a_i = 0,
as |G| is odd) and contains no e_i - e_j (elements distinct).
A cyclic ordering is bad iff it contains two disjoint edges {a,b},{c,d} with e_a+e_b-e_c-e_d in P_A.
So it suffices to show: for every set S of "edge-pair relations" (vectors e_a+e_b-e_c-e_d, {a,b},{c,d}
disjoint) that is closed (every edge-pair relation in span_{Z[1/2]}(S) lies in S) and consistent
(no e_i-e_j in span_{Z[1/2]}(S)), some Hamilton cycle of K_n contains no relation of S.
(Given A, take S = P_A ∩ {edge-pair relations}; S is closed and consistent.)
We enumerate ALL closed consistent S by include/exclude DFS and check each.
"""
import sys, itertools
from fractions import Fraction

def echelon_add(basis, v):
    """basis: list of integer rows in echelon form (dict pivot->row). Return new basis (Z-span of basis+v), echelon."""
    rows = [list(r) for r in basis] + [list(v)]
    # integer row reduction (Hermite-like) to echelon
    n = len(v)
    out = []
    col = 0
    rows = [r for r in rows if any(r)]
    while rows and col < n:
        nz = [r for r in rows if r[col] != 0]
        z = [r for r in rows if r[col] == 0]
        if not nz:
            col += 1
            continue
        # euclid on column col among nz
        while len(nz) > 1:
            nz.sort(key=lambda r: abs(r[col]))
            p = nz[0]
            new = [p]
            for r in nz[1:]:
                q = r[col] // p[col]
                rr = [a - q * b for a, b in zip(r, p)]
                if rr[col] != 0:
                    new.append(rr)
                elif any(rr):
                    z.append(rr)
            nz = new
        p = nz[0]
        if p[col] < 0:
            p = [-a for a in p]
        out.append(p)
        rows = [r for r in z if any(r)]
        col += 1
    return out

def in_span(basis, r):
    """Is r in Z[1/2]-span of the (independent, echelon) integer rows `basis`?"""
    n = len(r)
    x = []
    res = [Fraction(a) for a in r]
    for b in basis:
        p = next(i for i in range(n) if b[i] != 0)
        c = res[p] / b[p]
        x.append(c)
        res = [ri - c * bi for ri, bi in zip(res, b)]
    if any(res):
        return False
    for c in x:
        d = c.denominator
        while d % 2 == 0:
            d //= 2
        if d != 1:
            return False
    return True

def run(n, verbose=True):
    V = list(range(n))
    edges = list(itertools.combinations(V, 2))
    rels = []
    relidx = {}
    for e, f in itertools.combinations(edges, 2):
        if set(e) & set(f):
            continue
        v = [0] * n
        v[e[0]] += 1; v[e[1]] += 1; v[f[0]] -= 1; v[f[1]] -= 1
        relidx[frozenset([e, f])] = len(rels)
        rels.append(v)
    diffs = []
    for i, j in itertools.combinations(V, 2):
        v = [0] * n; v[i] = 1; v[j] = -1
        diffs.append(v)
    # Hamilton cycles (fix vertex 0 first, second < last)
    cycmasks = []
    for perm in itertools.permutations(V[1:]):
        if perm[0] > perm[-1]:
            continue
        cyc = (0,) + perm
        es = [tuple(sorted((cyc[i], cyc[(i + 1) % n]))) for i in range(n)]
        m = 0
        for e, f in itertools.combinations(es, 2):
            k = relidx.get(frozenset([e, f]))
            if k is not None:
                m |= 1 << k
        cycmasks.append((cyc, m))
    R = len(rels)
    stats = {"leaves": 0, "mingood": None, "worst": None, "fail": []}

    def closure(basis):
        return [k for k in range(R) if in_span(basis, rels[k])]

    def dfs(i, basis, S, X):
        # S: frozenset of included (closed), X: set of excluded indices
        while i < R and (i in S):
            i += 1
        if i == R:
            stats["leaves"] += 1
            Smask = 0
            for k in S:
                Smask |= 1 << k
            good = [c for c, m in cycmasks if m & Smask == 0]
            if stats["mingood"] is None or len(good) < stats["mingood"]:
                stats["mingood"] = len(good)
                stats["worst"] = (sorted(S), good[:3])
            if not good:
                stats["fail"].append(sorted(S))
            return
        # include rels[i]
        nb = echelon_add(basis, rels[i])
        if not any(in_span(nb, d) for d in diffs):
            cl = closure(nb)
            if not (set(cl) & X):
                dfs(i + 1, nb, frozenset(cl), X)
        # exclude
        dfs(i + 1, basis, S, X | {i})

    dfs(0, [], frozenset(), set())
    if verbose:
        print(f"n={n}: relations={R}, cycles={len(cycmasks)}, closed consistent patterns={stats['leaves']}, "
              f"min #good cycles={stats['mingood']}, failures={len(stats['fail'])}")
        S, good = stats["worst"]
        print("  worst pattern relations:", [rels[k] for k in S])
        print("  some good cycles:", good)
    return stats

if __name__ == "__main__":
    for n in map(int, sys.argv[1:]):
        run(n)
