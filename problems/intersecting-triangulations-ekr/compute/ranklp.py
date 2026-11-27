"""Experiment: symmetry-reduced LP  max sum w  s.t. w(H) <= alpha(H) for H in a pool (cliques by column generation,
plus closed Kneser neighbourhoods N[t] and pair-neighbourhoods). Floating point; exploratory."""
import sys, time, itertools
import numpy as np
from scipy.optimize import linprog
from common import setup
from cliquelp import max_weight_clique

def mis(nb, S):
    """exact alpha of induced subgraph on vertex list S (simple bitset B&B)."""
    S = list(S); k = len(S); loc = {v: i for i, v in enumerate(S)}
    adj = [0]*k
    for i, v in enumerate(S):
        a = 0; x = nb[v]
        for j, u in enumerate(S):
            if x >> u & 1: a |= 1 << j
        adj[i] = a
    best = [0]
    def greedy_color_bound(P):
        # number of colour classes in greedy colouring = upper bound on alpha? no: use clique cover of complement
        # alpha <= number of cliques in a greedy clique cover (cliques in G)
        cnt = 0
        while P:
            v = (P & -P).bit_length()-1; Q = P & adj[v]; P &= ~(1 << v)
            while Q:
                u = (Q & -Q).bit_length()-1; P &= ~(1 << u); Q &= adj[u] & ~(1<<u)
            cnt += 1
        return cnt
    def rec(P, size):
        if size > best[0]: best[0] = size
        if not P: return
        if size + greedy_color_bound(P) <= best[0]: return
        v = (P & -P).bit_length()-1
        # branch: take v, or drop v
        rec(P & ~adj[v] & ~(1 << v), size+1)
        rec(P & ~(1 << v), size)
    rec((1 << k)-1, 0)
    return best[0]

def run(N):
    D, T, vperms, orb, reps, nb = setup(N); n = len(T); R = len(reps)
    osize = [0]*R
    for v in range(n): osize[orb[v]] += 1
    rows = []; rhs = []; seen = set()
    def add(S, a):
        row = [0]*R
        for v in S: row[orb[v]] += 1
        key = (tuple(row), a)
        if key not in seen: seen.add(key); rows.append(row); rhs.append(a)
    for r in range(R): add([reps[r]], 1)
    t0 = time.time()
    for r in range(R):
        t = reps[r]; S = [t] + [u for u in range(n) if nb[t] >> u & 1]
        add(S, mis(nb, S))
    print("neighbourhood rows added", time.time()-t0, flush=True)
    for it in range(500):
        res = linprog(-np.array(osize, float), A_ub=np.array(rows, float), b_ub=np.array(rhs, float), bounds=(0, None), method="highs")
        wo = res.x; w = [wo[orb[v]] for v in range(n)]
        f = max_weight_clique(nb, w, n, N//2, 1+1e-9)
        if not f: break
        for cw, cl in f[-20:]: add(cl, 1)
    print(f"N={N} rank-LP (cliques + N[t]) = {-res.fun:.6f}")
    return wo, rows, rhs

if __name__ == "__main__":
    run(int(sys.argv[1]))
