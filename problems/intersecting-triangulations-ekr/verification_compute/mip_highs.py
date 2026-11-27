"""Verifier's exact MIP for alpha(KG(T_N)) with HiGHS (branch-and-cut engine unrelated to CP-SAT / RC2).
Variables x_t in {0,1} (t in T_N).  Constraints: for each clique Q of the Kneser graph (pairwise diagonal-DISJOINT
triangulations) sum_{t in Q} x_t <= 1, where the cliques form a greedy EDGE CLIQUE COVER (every disjoint pair lies in
some Q), so feasible 0/1 points are exactly the intersecting families.  Objective max sum x_t.
Modes:  max            -> alpha(N)
        noear          -> add, for each ear e, sum_{t not containing e} x_t >= 1  (family not contained in any ear-star)
                          -> max size of an intersecting family not inside an ear-star.
Every claimed optimum's solution is re-checked by brute force; the MIP dual bound is reported."""
import sys, time, numpy as np, highspy, graph

def edge_clique_cover(A, seed=0):
    n = len(A); unc = A.copy(); np.fill_diagonal(unc, False); cl = []
    rng = np.random.default_rng(seed)
    for i in range(n):
        while unc[i].any():
            j = int(np.flatnonzero(unc[i])[0]); Q = [i, j]
            cand = A[i] & A[j]
            while cand.any():
                c = np.flatnonzero(cand)
                score = unc[c][:, Q].sum(1) * 1000 + rng.integers(0, 1000, len(c))
                k = int(c[np.argmax(score)]); Q.append(k); cand &= A[k]
            for a in Q:
                for b in Q: unc[a, b] = False
            cl.append(Q)
    # sanity: every edge covered, every Q a clique
    cov = np.zeros_like(A)
    for Q in cl:
        for a in Q:
            for b in Q:
                if a != b: assert A[a, b]; cov[a, b] = True
    assert (cov == (A & ~np.eye(n, dtype=bool))).all()
    return cl

def solve(N, mode, threads=4, tlim=1e9):
    T, D, idx, M = graph.load(N); n = len(T); A = graph.kneser_adj(M)
    t0 = time.time(); cl = edge_clique_cover(A)
    print(f"N={N} n={n} edges={(A.sum())//2} cover cliques={len(cl)} sizes={np.bincount([len(q) for q in cl]).tolist()} ({time.time()-t0:.1f}s)", flush=True)
    h = highspy.Highs(); h.setOptionValue("threads", threads); h.setOptionValue("time_limit", float(tlim))
    h.setOptionValue("mip_rel_gap", 0.0); h.setOptionValue("mip_abs_gap", 0.0); h.setOptionValue("output_flag", True)
    h.setOptionValue("log_dev_level", 0)
    inf = highspy.kHighsInf
    for _ in range(n): h.addVar(0.0, 1.0)
    h.changeColsIntegrality(n, np.arange(n, dtype=np.int32), np.array([highspy.HighsVarType.kInteger]*n))
    h.changeColsCost(n, np.arange(n, dtype=np.int32), -np.ones(n))
    for Q in cl:
        h.addRow(-inf, 1.0, len(Q), np.array(Q, dtype=np.int32), np.ones(len(Q)))
    if mode == "noear":
        for i in range(N):
            e = tuple(sorted((i, (i+2) % N))); b = idx[e]
            S = [k for k in range(n) if not (int(M[k]) >> b) & 1]
            h.addRow(1.0, inf, len(S), np.array(S, dtype=np.int32), np.ones(len(S)))
    h.run()
    st = h.getModelStatus(); info = h.getInfo()
    sol = np.array(h.getSolution().col_value) > 0.5
    F = np.flatnonzero(sol)
    # brute-force re-check of incumbent
    for a in F:
        assert not A[a, F].any(), "incumbent not intersecting"
    if mode == "noear":
        for i in range(N):
            b = idx[tuple(sorted((i, (i+2) % N)))]
            assert any(not (int(M[k]) >> b) & 1 for k in F)
    print(f"RESULT N={N} mode={mode} status={h.modelStatusToString(st)} incumbent={len(F)} "
          f"dual_bound={-info.mip_dual_bound:.6f} nodes={info.mip_node_count} time={time.time()-t0:.1f}s", flush=True)
    common = set(D)
    for k in F: common &= set(T[k])
    print("  common diagonals of incumbent:", sorted(common))
    return F

if __name__ == "__main__":
    solve(int(sys.argv[1]), sys.argv[2], threads=int(sys.argv[3]) if len(sys.argv) > 3 else 4)
