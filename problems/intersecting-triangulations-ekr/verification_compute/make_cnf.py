"""Verifier's own CNF:  'there is an intersecting family of triangulations of the convex N-gon of size >= K'.
vars 1..n: x_t (triangulation t, in order of tri_N{N}.txt).
 (1) for every diagonal-disjoint pair s<t:   (-x_s v -x_t)
 (2) a partition of T_N into classes P_1..P_m, each a set of PAIRWISE DISJOINT triangulations (so by (1) at most one
     x per class is true); y_j <-> OR_{t in P_j} x_t   (both directions encoded)
 (3) sum_j y_j >= K via Sinz sequential counter on the negations: at most m-K of the y_j are false.
Since sum_t x_t = sum_j y_j for every assignment satisfying (1)-(2), (1)-(3) is SAT iff alpha >= K.
Optional cube (orbit symmetry breaking) via --cube r: unit clauses x_{rep_r} and -x_s for every s in orbits < r.
Writes the CNF and a .meta json (classes, n)."""
import sys, json, numpy as np, graph

def vertex_clique_partition(A, M, seed=1):
    n = len(A); rem = np.ones(n, bool); P = []
    rng = np.random.default_rng(seed)
    while rem.any():
        # pick the remaining vertex of smallest remaining degree, extend greedily (prefer low remaining degree)
        c = np.flatnonzero(rem); deg = (A[c][:, c]).sum(1)
        v = int(c[np.argmin(deg + rng.random(len(c)))]); Q = [v]; cand = A[v] & rem
        while cand.any():
            cc = np.flatnonzero(cand); d2 = (A[cc][:, cc]).sum(1)
            k = int(cc[np.argmax(d2 + rng.random(len(cc)))]); Q.append(k); cand &= A[k]
        for a in Q: rem[a] = False
        P.append(Q)
    for Q in P:
        for a in Q:
            for b in Q:
                if a != b: assert A[a, b]
    assert sorted(x for Q in P for x in Q) == list(range(n))
    return P

def build(N, K, cube=None):
    T, D, idx, M = graph.load(N); n = len(T); A = graph.kneser_adj(M)
    P = vertex_clique_partition(A, M); m = len(P)
    cls = []; nv = n
    for i in range(n):
        for j in np.flatnonzero(A[i, i+1:]) + i + 1: cls.append([-(i+1), -(int(j)+1)])
    y = list(range(nv+1, nv+m+1)); nv += m
    for j, Q in enumerate(P):
        cls.append([-y[j]] + [q+1 for q in Q])
        for q in Q: cls.append([y[j], -(q+1)])
    # at most R = m-K of the literals z_j = -y_j are true (Sinz LTSEQ); R>=0 required
    R = m - K
    z = [-v for v in y]
    if R < 0:
        cls.append([])  # trivially UNSAT
    elif R == 0:
        for l in z: cls.append([-l])
    else:
        s = [[0]*(R+1) for _ in range(m)]
        for i in range(m):
            for k in range(1, R+1): nv += 1; s[i][k] = nv
        cls.append([-z[0], s[0][1]])
        for k in range(2, R+1): cls.append([-s[0][k]])
        for i in range(1, m):
            cls.append([-z[i], s[i][1]]); cls.append([-s[i-1][1], s[i][1]])
            for k in range(2, R+1):
                cls.append([-z[i], -s[i-1][k-1], s[i][k]]); cls.append([-s[i-1][k], s[i][k]])
            cls.append([-z[i], -s[i-1][R]])
    if cube is not None:
        perms = graph.dihedral_vertex_perms(N, T)
        orb = -np.ones(n, int); reps = []
        for v in range(n):
            if orb[v] < 0:
                reps.append(v)
                for g in perms: orb[g[v]] = len(reps)-1
        r = cube; cls.append([reps[r]+1])
        for s_ in range(n):
            if orb[s_] < r: cls.append([-(s_+1)])
    return n, m, nv, cls, P

if __name__ == "__main__":
    N, K, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    cube = int(sys.argv[4]) if len(sys.argv) > 4 else None
    n, m, nv, cls, P = build(N, K, cube)
    with open(out, "w") as f:
        f.write(f"p cnf {nv} {len(cls)}\n")
        for c in cls: f.write(" ".join(map(str, c)) + " 0\n")
    json.dump({"N": N, "K": K, "n": n, "classes": P}, open(out + ".meta.json", "w"))
    print(f"N={N} K={K}: n={n} classes m={m} (bound from partition alone: {m}) vars={nv} clauses={len(cls)}")
