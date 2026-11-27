"""Fractional clique-cover LP (dual: clique-constrained fractional stable set) for KG(T_N),
symmetry-reduced to D_N vertex orbits, solved by cutting planes with exact max-weight-clique separation."""
import sys, time, json
import numpy as np
from scipy.optimize import linprog
from common import setup

def max_weight_clique(nb, w, n, kmax, thresh):
    """Return list of cliques with weight > thresh (up to some), searching exhaustively with bound."""
    order = sorted(range(n), key=lambda v: -w[v])
    rank = {v: r for r, v in enumerate(order)}
    found = []; best = [thresh]
    W = w
    def rec(cl, cw, cand_list):
        if cw > best[0] + 1e-12:
            found.append((cw, list(cl)))
            best[0] = cw
        if len(cl) == kmax: return
        # bound: cw + top (kmax-len) weights in cand
        rem = kmax - len(cl)
        top = sum(W[v] for v in cand_list[:rem])
        if cw + top <= best[0] + 1e-12: return
        for idx, v in enumerate(cand_list):
            if cw + W[v]*rem <= best[0] + 1e-12 and True:
                # since list sorted desc, further v have smaller weight; bound cw + W[v]*rem is valid upper bound
                break
            nv = nb[v]
            nc = [u for u in cand_list[idx+1:] if nv >> u & 1]
            cl.append(v); rec(cl, cw + W[v], nc); cl.pop()
    rec([], 0.0, [v for v in order if w[v] > 1e-12])
    return found

def run(N, maxit=2000):
    t0 = time.time()
    D, T, vperms, orb, reps, nb = setup(N); n = len(T); R = len(reps)
    osize = [0]*R
    for v in range(n): osize[orb[v]] += 1
    kmax = N // 2
    rows = []; seen = set()
    def add(cl):
        row = [0]*R
        for v in cl: row[orb[v]] += 1
        t = tuple(row)
        if t not in seen: seen.add(t); rows.append((t, list(cl)))
    # initial: cliques = single edges? start with ear-perfect-free start: each vertex alone (w_v<=1)
    for r in range(R): add([reps[r]])
    for it in range(maxit):
        A = np.array([r[0] for r in rows], float)
        c = -np.array(osize, float)
        res = linprog(c, A_ub=A, b_ub=np.ones(len(rows)), bounds=(0, None), method="highs")
        wo = res.x; val = -res.fun
        w = [wo[orb[v]] for v in range(n)]
        f = max_weight_clique(nb, w, n, kmax, 1 + 1e-9)
        if not f:
            break
        for cw, cl in f[-20:]: add(cl)
        print(f"it {it} LP={val:.6f} rows={len(rows)} viol={f[-1][0]:.6f} t={time.time()-t0:.1f}", flush=True)
    print(f"N={N} final clique-LP value {val:.9f}  (C_(N-3) target) rows={len(rows)} time {time.time()-t0:.1f}s")
    return val, wo, rows, res

if __name__ == "__main__":
    run(int(sys.argv[1]))
