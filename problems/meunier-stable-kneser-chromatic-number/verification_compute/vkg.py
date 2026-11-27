"""Verifier's independent code: enumerate KG_s(n,k) via gap compositions, check upper colouring,
write own CNF (ALO + edge clauses [+ optional fixing of the s 'arithmetic' sets {j, j+s, ..., j+(k-1)s} to colours 0..s-1]
[+ optional nostar clauses])."""
import sys, itertools, math

def verts(n, k, s):
    out = set()
    def comps(rem, parts):  # compositions of rem into `parts` parts each >= s
        if parts == 1:
            if rem >= s: yield (rem,)
            return
        for g in range(s, rem - s*(parts-1) + 1):
            for rest in comps(rem - g, parts-1): yield (g,) + rest
    for gaps in comps(n, k):
        for a in range(n):
            pts = [a]
            for g in gaps[:-1]: pts.append((pts[-1] + g) % n)
            out.add(frozenset(pts))
    V = sorted(out, key=lambda K: tuple(sorted(K)))
    # direct definition check, 1-based [n] with s <= |i-j| <= n-s
    for K in V:
        assert len(K) == k
        for i, j in itertools.combinations(sorted(x+1 for x in K), 2):
            assert s <= abs(i-j) <= n - s
    # completeness check vs brute force (small only)
    if math.comb(n, k) <= 3_000_000:
        bf = [K for K in itertools.combinations(range(1, n+1), k) if all(s <= abs(i-j) <= n-s for i, j in itertools.combinations(K, 2))]
        assert len(bf) == len(V), (len(bf), len(V))
    return V

def upper_ok(n, k, s, V):
    t = n - s*k + s
    col = [min(min(K), t-1) for K in V]   # 0-based element labels; colour in 0..t-1
    assert max(col) <= t-1
    for a, b in itertools.combinations(range(len(V)), 2):
        if not (V[a] & V[b]) and col[a] == col[b]: return False
    return True

def cnf(n, k, s, c, fix=True, nostar=False):
    V = verts(n, k, s); N = len(V)
    x = lambda v, j: v*c + j + 1
    idx = {K: i for i, K in enumerate(V)}
    cl = [[x(v, j) for j in range(c)] for v in range(N)]
    m = [sum(1 << e for e in K) for K in V]
    for a in range(N):
        for b in range(a+1, N):
            if m[a] & m[b] == 0:
                for j in range(c): cl.append([-x(a, j), -x(b, j)])
    if nostar:
        for j in range(c):
            for i in range(n): cl.append([x(v, j) for v in range(N) if not (m[v] >> i) & 1])
    if fix:
        Q = [frozenset((j + s*t) % n for t in range(k)) for j in range(s)]
        if fix == "max":   # search for floor(n/k) pairwise disjoint vertices (DFS from the end of the vertex list)
            target = n // k; best = []
            def rec(i, cur, used):
                nonlocal best
                if len(cur) > len(best): best = list(cur)
                if len(best) >= target: return True
                for a in range(i, -1, -1):
                    if m[a] & used == 0:
                        if rec(a - 1, cur + [V[a]], used | m[a]): return True
                return False
            rec(N - 1, [], 0); Q = best
        assert all(not (A & B) for A, B in itertools.combinations(Q, 2))
        assert all(not (A & B) for A, B in itertools.combinations(Q, 2))
        for j, K in enumerate(Q[:c]): cl.append([x(idx[K], j)])
    return N*c, cl, V

if __name__ == "__main__":
    s, k, n, c = map(int, sys.argv[1:5]); out = sys.argv[5]; opts = sys.argv[6:]
    nv, cl, V = cnf(n, k, s, c, fix=("max" if "fixmax" in opts else ("nofix" not in opts)), nostar="nostar" in opts)
    print(f"s={s} k={k} n={n} N={len(V)} upper_proper={upper_ok(n,k,s,V)} c={c} clauses={len(cl)}")
    with open(out, "w") as f:
        f.write(f"p cnf {nv} {len(cl)}\n")
        for C in cl: f.write(" ".join(map(str, C)) + " 0\n")
