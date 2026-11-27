# Check every clause of a CNF is either (a) "edges of a NN n-matching on [m] not all red" (all positive; var TRUE=blue),
# (b) "... not all blue" (all negative), or (c) one of the explicitly allowed unit clauses.
import sys
from collections import Counter
def var_of(m):
    v = {}; k = 1
    for i in range(1, m+1):
        for j in range(i+1, m+1):
            v[(i, j)] = k; k += 1
    return v
def check(path, n, m, allowed_units):
    V = var_of(m); E = {k: e for e, k in V.items()}; nv = len(V)
    toks = open(path).read().split()
    assert toks[0] == 'p' and toks[1] == 'cnf'
    hv, hc = int(toks[2]), int(toks[3])
    assert hv == nv, ('header vars', hv, nv)
    clauses = []; cur = []
    for t in toks[4:]:
        x = int(t)
        if x == 0: clauses.append(cur); cur = []
        else:
            assert 1 <= abs(x) <= nv; cur.append(x)
    assert cur == [], 'unterminated clause'
    assert len(clauses) == hc, ('clause count', len(clauses), hc)
    stats = Counter(); units = []
    seen = set()
    for cl in clauses:
        if len(cl) == 1:
            assert cl[0] in allowed_units, ('unexpected unit', cl, E[abs(cl[0])])
            units.append(cl[0]); stats['unit'] += 1; continue
        assert len(cl) == n, ('bad length', cl)
        s = {x > 0 for x in cl}
        assert len(s) == 1, ('mixed signs', cl)
        es = sorted(E[abs(x)] for x in cl)
        assert len(set(es)) == n
        pts = [p for e in es for p in e]
        assert len(set(pts)) == 2*n, ('not a matching', es)
        for a in range(n):
            for b in range(n):
                if a != b:
                    (i, j), (s_, t) = es[a], es[b]
                    assert not (i < s_ < t < j), ('nested', es)
        stats['pos' if cl[0] > 0 else 'neg'] += 1
        seen.add((cl[0] > 0, tuple(es)))
    stats['distinct_matching_clauses'] = len(seen)
    return stats, sorted(set(units)), V
if __name__ == '__main__':
    path, n, m = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    cube = len(sys.argv) > 4 and sys.argv[4] == 'cube'
    V = var_of(m)
    allowed = {-V[(1, m)]}
    if cube: allowed |= {V[(1, 2)], -V[(1, 2)], V[(m-1, m)], -V[(m-1, m)]}
    st, units, _ = check(path, n, m, allowed)
    names = {V[e]: e for e in V}
    print(path, dict(st), 'units:', [('blue' if u > 0 else 'red', names[abs(u)]) for u in units])
