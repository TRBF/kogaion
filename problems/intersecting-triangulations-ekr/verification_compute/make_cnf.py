"""Verifier's own CNF:  'there is an intersecting family of triangulations of the convex N-gon of size >= K'.
vars 1..n: x_t (triangulation t, in order of tri_N{N}.txt).
 (1) for every diagonal-disjoint pair s<t:   (-x_s v -x_t)
 (2) a partition of T_N into classes P_1..P_m, each a set of PAIRWISE DISJOINT triangulations (so by (1) at most one
     x per class is true); y_j <-> OR_{t in P_j} x_t   (both directions encoded)
 (3) sum_j y_j >= K via Sinz sequential counter on the negations: at most m-K of the y_j are false.
Since sum_t x_t = sum_j y_j for every assignment satisfying (1)-(2), (1)-(3) is SAT iff alpha >= K.
Optional "noear": adds, for every ear e, the clause OR_{t not containing e} x_t.
Optional cube (orbit symmetry breaking) via --cube r: unit clauses x_{rep_r} and -x_s for every s in orbits < r.
Writes the CNF and a .meta json (classes, n)."""
import sys, json, numpy as np, graph

def vertex_clique_partition(A, M, seed=1):
    n = len(A); rem = np.ones(n, bool); P = []
    rng = np.random.default_rng(seed)
    degrem = A.sum(1).astype(np.int64) if n > 2000 else None   # fast path for large n (N>=11)
    while rem.any():
        if degrem is not None:
            c = np.flatnonzero(rem); v = int(c[np.argmin(degrem[c] + rng.random(len(c)))]); Q = [v]; cand = A[v] & rem
            while cand.any():
                cc = np.flatnonzero(cand); d2 = (A[cc][:, cc]).sum(1)
                k = int(cc[np.argmax(d2 + rng.random(len(cc)))]); Q.append(k); cand &= A[k]
            for a in Q: rem[a] = False
            degrem -= A[:, Q].sum(1)
            P.append(Q); continue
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

def sinz_atmost(z, R, nv, cls):
    """Sinz sequential counter: append clauses forcing 'at most R of the literals z are true'; returns new nv."""
    m = len(z)
    if R < 0:
        cls.append([]); return nv
    if R == 0:
        for l in z: cls.append([-l])
        return nv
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
    return nv

def build(N, K, cube=None, noear=False):
    T, D, idx, M = graph.load(N); n = len(T); A = graph.kneser_adj(M)
    P = vertex_clique_partition(A, M); m = len(P)
    cls = []; nv = n
    for i in range(n):
        for j in np.flatnonzero(A[i, i+1:]) + i + 1: cls.append([-(i+1), -(int(j)+1)])
    y = list(range(nv+1, nv+m+1)); nv += m
    for j, Q in enumerate(P):
        cls.append([-y[j]] + [q+1 for q in Q])
        for q in Q: cls.append([y[j], -(q+1)])
    # at most R = m-K of the literals z_j = -y_j are true (Sinz LTSEQ)
    nv = sinz_atmost([-v for v in y], m - K, nv, cls)
    if noear:
        # (4) family is not contained in the star of any ear e={i,i+2}: some chosen t avoids e
        for i in range(N):
            b = idx[tuple(sorted((i, (i+2) % N)))]
            cls.append([k+1 for k in range(n) if not (int(M[k]) >> b) & 1])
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
    noear = "noear" in sys.argv[4:]
    cubes = [a for a in sys.argv[4:] if a.isdigit()]
    cube = int(cubes[0]) if cubes else None
    n, m, nv, cls, P = build(N, K, cube, noear)
    with open(out, "w") as f:
        f.write(f"p cnf {nv} {len(cls)}\n")
        for c in cls: f.write(" ".join(map(str, c)) + " 0\n")
    json.dump({"N": N, "K": K, "n": n, "classes": P}, open(out + ".meta.json", "w"))
    print(f"N={N} K={K} noear={noear} cube={cube}: n={n} classes m={m} (bound from partition alone: {m}) vars={nv} clauses={len(cls)}")
