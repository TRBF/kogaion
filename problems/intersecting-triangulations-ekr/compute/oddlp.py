"""Symmetry-reduced LP: max sum w s.t. clique inequalities (column generation, exact separation) and odd-cycle
inequalities (exact separation via bipartite double cover + Dijkstra). Floating point; exploratory."""
import sys, time
import numpy as np
from scipy.optimize import linprog
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra
from common import setup
from cliquelp import max_weight_clique

def run(N, maxit=300):
    D, T, vperms, orb, reps, nb = setup(N); n = len(T); R = len(reps)
    osize = [0]*R
    for v in range(n): osize[orb[v]] += 1
    E = [(i, j) for i in range(n) for j in range(i+1, n) if nb[i] >> j & 1]
    Ei = np.array([e[0] for e in E]); Ej = np.array([e[1] for e in E])
    rows, rhs, seen = [], [], set()
    def add(S, a):
        row = [0]*R
        for v in S: row[orb[v]] += 1
        key = (tuple(row), a)
        if key not in seen: seen.add(key); rows.append(row); rhs.append(a); return True
        return False
    for r in range(R): add([reps[r]], 1)
    t0 = time.time()
    for it in range(maxit):
        res = linprog(-np.array(osize, float), A_ub=np.array(rows, float), b_ub=np.array(rhs, float), bounds=(0, None), method="highs")
        wo = res.x; w = np.array([wo[orb[v]] for v in range(n)]); val = -res.fun
        new = 0
        f = max_weight_clique(nb, list(w), n, N//2, 1+1e-7)
        for cw, cl in f[-10:]: new += add(cl, 1)
        # odd cycles: double cover nodes v (side0) and v+n (side1); edge weight (1-w_u-w_v)
        c = np.maximum(1 - w[Ei] - w[Ej], 0) + 1e-12
        A = csr_matrix((np.concatenate([c, c, c, c]), (np.concatenate([Ei, Ei+n, Ej, Ej+n]), np.concatenate([Ej+n, Ej, Ei+n, Ei]))), shape=(2*n, 2*n))
        dist, pred = dijkstra(A, indices=reps, return_predecessors=True)
        for k, r in enumerate(reps):
            if dist[k, r+n] < 1 - 1e-6:
                # recover walk r -> r+n
                path = []; x = r+n
                while x != r and x >= 0: path.append(x % n); x = pred[k, x]
                path.append(r)
                # walk may repeat vertices; extract a simple odd cycle
                cyc = extract_odd_cycle(path[::-1], nb)
                if cyc and sum(w[v] for v in cyc) > (len(cyc)-1)/2 + 1e-7:
                    new += add(cyc, (len(cyc)-1)//2)
        print(f"it {it} LP={val:.6f} rows={len(rows)} new={new} t={time.time()-t0:.1f}", flush=True)
        if not new: break
    print(f"N={N} clique+odd-cycle LP = {val:.6f}")
    return wo

def extract_odd_cycle(walk, nb):
    # walk: closed walk of odd length (walk[0]==walk[-1]) ; find simple odd subcycle
    seq = walk[:-1]; L = len(seq)
    last = {}
    for i, v in enumerate(seq + [seq[0]]):
        if v in last:
            j = last[v]; sub = seq[j:i] if i < L else seq[j:]
            if len(sub) % 2 == 1 and len(sub) >= 3: return sub
            rest = seq[:j] + seq[i:] if i < L else seq[:j]
            if len(rest) % 2 == 1 and len(rest) >= 3:
                return extract_odd_cycle(rest + [rest[0]], nb)
            return None
        last[v] = i
    return seq if len(seq) % 2 == 1 else None

if __name__ == "__main__":
    run(int(sys.argv[1]))
