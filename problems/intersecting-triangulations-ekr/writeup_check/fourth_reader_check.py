"""Fourth-reader structural check of the N=10 CNFs (vc_10_430.cnf, ne_10_429.cnf) against an independent
recursive enumeration of T_10.  Checks that every clause is of one of the forms of the documented encoding,
so that any intersecting family of size >= K (resp. any size-429 intersecting family other than an ear-star)
extends to a satisfying assignment."""
import sys, json, itertools
from functools import lru_cache
N = 10
def tris(a, b):  # triangulations of polygon a..b (vertices a<..<b) as frozensets of chords, side (a,b) is the base
    if b - a < 2: return [frozenset()]
    out = []
    for c in range(a+1, b):
        for L in tris(a, c):
            for R in tris(c, b):
                s = set(L) | set(R)
                if c - a >= 2: s.add((a, c))
                if b - c >= 2: s.add((c, b))
                out.append(frozenset(s))
    return out
T = tris(0, N-1)
assert len(T) == 1430 == len(set(T))
base = "/data/code/conjecturesgobrr/problems/intersecting-triangulations-ekr/verification_compute/"
file_T = [frozenset(tuple(map(int, d.split("-"))) for d in l.split()) for l in open(base + f"tri_N{N}.txt")]
assert sorted(map(sorted, file_T)) == sorted(map(sorted, T)), "tri_N10.txt differs from independent enumeration"
n = len(file_T)
def check(fname, K, noear):
    meta = json.load(open(base + "work/" + fname + ".meta.json"))
    P = meta["classes"]; m = len(P)
    assert sorted(q for Q in P for q in Q) == list(range(n))
    for Q in P:
        for a, b in itertools.combinations(Q, 2): assert not (file_T[a] & file_T[b])
    lines = open(base + "work/" + fname).read().split("\n")
    hdr = lines[0].split(); nv, nc = int(hdr[2]), int(hdr[3])
    cls = [tuple(map(int, l.split()[:-1])) for l in lines[1:] if l.strip()]
    assert len(cls) == nc
    y = {j: n+1+j for j in range(m)}; ymax = n + m
    disj = {(i, j) for i in range(n) for j in range(i+1, n) if not (file_T[i] & file_T[j])}
    seen_disj = set(); ydef = set(); counter = []; noears = []
    for c in cls:
        xs = [l for l in c if abs(l) <= n]
        if len(c) == 2 and all(l < 0 and abs(l) <= n for l in c):
            i, j = sorted(-l-1 for l in c); assert (i, j) in disj; seen_disj.add((i, j)); continue
        if xs and all(l > 0 and l <= n for l in c):     # noear clause
            assert noear; noears.append(c); continue
        if xs:  # y-definition
            ys = [l for l in c if n < abs(l) <= ymax]; assert len(ys) == 1 and len(c) == len(xs) + 1
            ydef.add(c); continue
        counter.append(c)
    assert seen_disj == disj, "missing disjointness clauses (harmless for soundness, but report)"
    # y definitions exactly as documented
    exp = set()
    for j, Q in enumerate(P):
        exp.add(tuple([-y[j]] + [q+1 for q in Q]))
        for q in Q: exp.add((y[j], -(q+1)))
    assert ydef == exp
    # counter: regenerate Sinz 'at most R of -y_j' with an own implementation and compare clause multisets
    R = m - K; z = [-y[j] for j in range(m)]; v = ymax; s = {}
    for i in range(m):
        for k in range(1, R+1): v += 1; s[i, k] = v
    own = [(-z[0], s[0, 1])] + [(-s[0, k],) for k in range(2, R+1)]
    for i in range(1, m):
        own += [(-z[i], s[i, 1]), (-s[i-1, 1], s[i, 1])]
        for k in range(2, R+1): own += [(-z[i], -s[i-1, k-1], s[i, k]), (-s[i-1, k], s[i, k])]
        own.append((-z[i], -s[i-1, R]))
    assert sorted(own) == sorted(counter), "counter clauses differ"
    assert v == nv
    if noear:
        D = {d: k for k, d in enumerate(sorted({d for t in file_T for d in t}))}
        expn = set()
        for i in range(N):
            e = tuple(sorted((i, (i+2) % N)))
            expn.add(tuple(k+1 for k in range(n) if e not in file_T[k]))
        assert set(noears) == expn and len(noears) == N
    print(f"{fname}: OK  n={n} m={m} K={K} R={R} vars={nv} clauses={nc}: {len(disj)} disjointness, {len(ydef)} class-def, {len(counter)} counter, {len(noears)} no-ear clauses")
check("vc_10_430.cnf", 430, False)
check("ne_10_429.cnf", 429, True)
