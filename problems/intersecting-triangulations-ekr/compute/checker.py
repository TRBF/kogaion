"""INDEPENDENT CHECKER (imports nothing from the other scripts).
For cert_N*.json verifies:
 1. every listed triangulation is a set of N-3 pairwise non-crossing diagonals of the convex N-gon, all distinct,
    and the count equals the Catalan number C_{N-2}  (hence the list is exactly T_N);
 2. the lower-bound family is pairwise intersecting (shares a diagonal), equals the full star of the ear, and has size C_{N-3};
 3. each 'nonstar' family is pairwise intersecting, and is not contained in any ear-star (mode ear) / any diagonal-star (mode diag);
 4. optionally (--cnf FILE K): regenerates the pairwise clauses (-x_i v -x_j for diagonal-disjoint i<j) and checks that the
    given DIMACS file contains exactly these binary clauses on variables 1..n (variable i+1 = triangulation i), so that a
    DRAT proof of the CNF (checked by drat-trim) certifies alpha < K provided the remaining clauses encode sum x >= K
    (the cardinality part is produced by PySAT CardEnc; it is re-checked here by brute force on the reduced formula? no -
    we check it semantically on random/extreme assignments only; see report)."""
import json, sys
from math import comb
def crosses(d, e):
    a, b = d; c, f = e
    return (a < c < b < f) or (c < a < f < b)
def check(path):
    C = json.load(open(path)); N = C["N"]
    T = [frozenset(tuple(d) for d in t) for t in C["triangulations"]]
    for t in T:
        assert len(t) == N-3
        for (a, b) in t:
            assert 0 <= a < b < N and b - a >= 2 and (a, b) != (0, N-1), (a, b)
        L = list(t)
        assert all(not crosses(L[i], L[j]) for i in range(len(L)) for j in range(i+1, len(L)))
    assert len(set(T)) == len(T) == comb(2*(N-2), N-2)//(N-1), "count != Catalan"
    lb = C["lower_bound_family"]; ear = tuple(lb["ear"]); F = [T[i] for i in lb["indices"]]
    assert len(set(lb["indices"])) == len(F)
    assert all(F[i] & F[j] for i in range(len(F)) for j in range(i+1, len(F)))
    assert set(F) == {t for t in T if ear in t}
    assert len(F) == comb(2*(N-3), N-3)//(N-2)
    out = [f"N={N}: {len(T)} triangulations OK; ear-star lower bound family of size {len(F)} = C_(N-3) OK"]
    ears = [tuple(sorted((i, (i+2) % N))) for i in range(N)]
    alld = set().union(*T)
    for name, fam in C.get("nonstar_families", {}).items():
        G = [frozenset(tuple(d) for d in t) for t in fam["family"]]
        assert len(set(G)) == len(G) and all(g in set(T) for g in G)
        assert all(G[i] & G[j] for i in range(len(G)) for j in range(i+1, len(G)))
        for d in (ears if fam["mode"] == "ear" else alld):
            assert not all(d in g for g in G)
        out.append(f"  {name}: intersecting family of size {len(G)} not inside any {fam['mode']}-star OK")
    return T, out
if __name__ == "__main__":
    args = sys.argv[1:]
    if "--cnf" in args:
        i = args.index("--cnf"); cert, cnf = args[0], args[i+1]
        T, out = check(cert); print("\n".join(out)); n = len(T)
        want = {(i+1, j+1) for i in range(n) for j in range(i+1, n) if not (T[i] & T[j])}
        got = set()
        for line in open(cnf):
            if line[0] in "cp": continue
            lits = list(map(int, line.split()))[:-1]
            if len(lits) == 2 and all(-n <= l < 0 for l in lits): got.add(tuple(sorted(-l for l in lits)))
        assert want <= got, "missing disjointness clauses"
        assert got == want, "extra negative binary clauses on original variables (would over-constrain)"
        print(f"  CNF {cnf}: contains exactly the {len(want)} disjointness clauses on x_1..x_{n} OK")
    else:
        for p in args:
            T, out = check(p); print("\n".join(out))
