"""Independent audit of a base CNF produced by encode.py. Re-enumerates the vertex set by brute force
(cyclic distance >= s), in lexicographic order, and checks:
 (a) every ALO clause and every edge clause (-x_{A,j} v -x_{B,j}, A∩B=∅) is present => the CNF is a strengthening
     of 'proper c-colouring exists';
 (b) the unit clauses on primary variables assign distinct colours to pairwise-disjoint sets (clique fixing);
 (c) [if nostar] the extra primary-variable clauses are exactly {OR_{A not ∋ i} x_{A,j}} for all i,j;
 (d) no other clause consists only of primary variables (remaining clauses involve precedence aux vars).
usage: cnf_check.py s k n c file [nostar]"""
import sys, itertools
s, k, n, c = map(int, sys.argv[1:5]); fn = sys.argv[5]; nostar = "nostar" in sys.argv[6:]
dist = lambda a, b: min((a - b) % n, (b - a) % n)
V = sorted(K for K in itertools.combinations(range(n), k) if all(dist(a, b) >= s for a, b in itertools.combinations(K, 2)))
N = len(V); P = N * c
x = lambda v, j: v * c + j + 1
cls = set()
with open(fn) as f:
    f.readline()
    for line in f: cls.add(tuple(sorted(map(int, line.split()[:-1]))))
need = set()
for v in range(N): need.add(tuple(sorted(x(v, j) for j in range(c))))
for a, b in itertools.combinations(range(N), 2):
    if not set(V[a]) & set(V[b]):
        for j in range(c): need.add(tuple(sorted((-x(a, j), -x(b, j)))))
miss = need - cls; assert not miss, f"missing {len(miss)} required clauses"
prim = [cl for cl in cls if all(abs(l) <= P for l in cl)]
units = [cl[0] for cl in prim if len(cl) == 1 and cl[0] > 0]
neg = [cl[0] for cl in prim if len(cl) == 1 and cl[0] < 0]
uv = [((u - 1) // c, (u - 1) % c) for u in units]
assert len(set(j for _, j in uv)) == len(uv) and len(set(v for v, _ in uv)) == len(uv)
assert all(not set(V[a]) & set(V[b]) for (a, _), (b, _) in itertools.combinations(uv, 2)), "fixed vertices not a clique"
# negative units = precedence on the first non-fixed vertex: it may not use colours q+1..c-1 (0-based q = #fixed)
fixedv = set(v for v, _ in uv); v0 = min(v for v in range(N) if v not in fixedv); q = len(uv)
assert sorted(neg) == sorted(-x(v0, j) for j in range(q + 1, c)), "unexpected negative units"
assert sorted(j for _, j in uv) == list(range(q)), "fixed colours not 0..q-1"
extra = set(cl for cl in prim if len(cl) > 1) - need
star = set()
if nostar:
    for j in range(c):
        for i in range(n): star.add(tuple(sorted(x(v, j) for v in range(N) if i not in V[v])))
assert extra == star, f"unexpected primary clauses: {len(extra - star)} extra, {len(star - extra)} missing"
print(f"OK {fn}: N={N} required clauses present ({len(need)}), clique units {len(units)}, nostar={nostar} ({len(star)}), aux clauses {len(cls)-len(prim)}")
