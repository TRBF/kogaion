"""Independent CNF writer (no imports from other project files). Reads cert_N.json (whose triangulation list is verified
by checker.py) and writes DIMACS for: 'there is an intersecting family of size >= K'.
x_{i} (var i+1) = triangulation i is chosen. Clauses: (-x_i v -x_j) for every diagonal-disjoint pair.
Cardinality (one-directional sequential counter, Sinz-style): s(i,j) for 1<=i<=n, 1<=j<=K means 'at least j of x_1..x_i';
  s(i,j) -> s(i-1,j) v x_i ;  s(i,j) -> s(i-1,j) v s(i-1,j-1)  (with s(0,j)=False for j>=1, s(i-1,0)=True);  unit s(n,K).
Soundness: if x has >=K true variables, setting s(i,j) = [#true among x_1..x_i >= j] satisfies all clauses,
so UNSAT implies alpha < K."""
import json, sys
cert, K, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
C = json.load(open(cert)); T = [frozenset(tuple(d) for d in t) for t in C["triangulations"]]; n = len(T)
s = lambda i, j: n + (i-1)*K + j  # 1-based i,j
cl = []
for i in range(n):
    for j in range(i+1, n):
        if not (T[i] & T[j]): cl.append((-(i+1), -(j+1)))
for i in range(1, n+1):
    for j in range(1, K+1):
        if j > i: cl.append((-s(i, j),)); continue
        prev_j = [s(i-1, j)] if (i-1 >= j) else []          # s(i-1,j) is False if i-1<j
        cl.append(tuple([-s(i, j)] + prev_j + [i]))
        if j >= 2:
            cl.append(tuple([-s(i, j)] + prev_j + [s(i-1, j-1)]))   # i-1>=j-1 holds since j<=i
cl.append((s(n, K),))
with open(out, "w") as f:
    f.write(f"p cnf {n + n*K} {len(cl)}\n")
    for c in cl: f.write(" ".join(map(str, c)) + " 0\n")
print("vars", n + n*K, "clauses", len(cl))
