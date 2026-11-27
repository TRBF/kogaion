"""Encode 'KG_s(n,k) has a proper c-colouring' as CNF with symmetry breaking.
SB: (1) a clique of size q=min(c, floor(n/k)) of pairwise disjoint stable sets gets colours 1..q;
    (2) value precedence on the remaining colours q+1..c over the remaining vertices
        (colour j>q+1 may be used by vertex v_i only if colour j-1 is used by some earlier v_i').
Both are valid: any proper c-colouring can be colour-permuted to satisfy them.
usage: encode.py s k n c out.cnf [nosb]"""
import sys
from kg import build

def find_clique(V, masks, n, k):
    # greedy/backtrack search for floor(n/k) pairwise disjoint vertices
    target = n // k
    best = []
    def rec(start, cur, used):
        nonlocal best
        if len(cur) > len(best): best = list(cur)
        if len(best) == target: return True
        for i in range(start, len(V)):
            if masks[i] & used == 0:
                cur.append(i)
                if rec(i + 1, cur, used | masks[i]): return True
                cur.pop()
        return False
    rec(0, [], 0)
    return best

def encode(s, k, n, c, sb=True, check=True, nostar=False, hallR=0):
    V, masks, E, adj = build(n, k, s, check=check)
    N = len(V)
    var = lambda v, j: v * c + j + 1
    nv = N * c
    cls = []
    for v in range(N):
        cls.append([var(v, j) for j in range(c)])
    for (a, b) in E:
        for j in range(c):
            cls.append([-var(a, j), -var(b, j)])
    info = {"N": N, "E": len(E)}
    if nostar:
        # Reduction lemma (valid if chi(KG_s(n-1,k)) = n-1-sk+s = c): no colour class lies inside a star.
        # For every colour j and element i there is a vertex of colour j avoiding i.
        for j in range(c):
            for i in range(n):
                cls.append([var(v, j) for v in range(N) if masks[v] >> i & 1 == 0])
    if hallR:
        # Generalised lemma (valid if chi(KG_s(n-r,k)) >= n-r-sk+s for 1<=r<=hallR, needs n-r >= sk):
        # for any r colours and any r elements S, some vertex with one of these colours avoids S.
        from itertools import combinations
        assert n - hallR >= s * k
        for r in range(1, hallR + 1):
            for S in combinations(range(n), r):
                Sm = sum(1 << i for i in S)
                avoid = [v for v in range(N) if masks[v] & Sm == 0]
                for J in combinations(range(c), r):
                    cls.append([var(v, j) for j in J for v in avoid])
    if sb:
        Q = find_clique(V, masks, n, k)[:c]
        q = len(Q)
        info["clique"] = [sorted(V[i]) for i in Q]
        for j, v in enumerate(Q):
            cls.append([var(v, j)])
        rest = [v for v in range(N) if v not in set(Q)]
        if c - q >= 2:
            # u[i][j]: colour j (j>=q) used among rest[0..i]
            u = {}
            for i in range(len(rest)):
                for j in range(q, c):
                    nv += 1; u[i, j] = nv
            for i, v in enumerate(rest):
                for j in range(q, c):
                    # u[i,j] -> u[i-1,j] or x[v,j]
                    cl = [-u[i, j], var(v, j)]
                    if i > 0: cl.append(u[i - 1, j])
                    cls.append(cl)
                    # x[v,j] -> u[i,j];  u[i-1,j] -> u[i,j]
                    cls.append([-var(v, j), u[i, j]])
                    if i > 0: cls.append([-u[i - 1, j], u[i, j]])
                    # precedence: x[v,j] (j>q) -> u[i-1,j-1]
                    if j > q:
                        if i == 0: cls.append([-var(v, j)])
                        else: cls.append([-var(v, j), u[i - 1, j - 1]])
    return nv, cls, info, V

if __name__ == "__main__":
    s, k, n, c = map(int, sys.argv[1:5]); out = sys.argv[5]
    opts = sys.argv[6:]
    sb = "nosb" not in opts
    nostar = "nostar" in opts
    hallR = max([int(o[4:]) for o in opts if o.startswith("hall")] or [0])
    import math
    nv, cls, info, V = encode(s, k, n, c, sb=sb, nostar=nostar, hallR=hallR, check=math.comb(n, k) < 3_000_000)
    with open(out, "w") as f:
        f.write(f"p cnf {nv} {len(cls)}\n")
        for cl in cls: f.write(" ".join(map(str, cl)) + " 0\n")
    print(f"opts={opts} s={s} k={k} n={n} c={c} vertices={info['N']} edges={info['E']} vars={nv} clauses={len(cls)} clique={info.get('clique')}")
