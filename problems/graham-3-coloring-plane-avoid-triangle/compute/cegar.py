"""Counterexample-guided growth (float search; verify witnesses exactly later).

Maintain P and a T-free k-colouring c of P (SAT).  Candidate new points are
third vertices of copies of T on pairs of P.  For a candidate r, colour col is
'blocked' if some proposing pair (p,q) has c[p]==c[q]==col (then r cannot take
col without a monochromatic copy).  Add candidates with the most blocked
colours (ideally all k), re-solve, repeat until UNSAT or size limit.
"""
import numpy as np, time, sys, json
from scipy.spatial import cKDTree
from collections import defaultdict
from core import find_copies, solve, prune_degree, check_colouring


def placements(z):
    """For each side (as ordered vertex pair i->j) of T=(0,1,z): its length and
    the relative third-vertex positions w (both mirror images)."""
    V = [0j, 1 + 0j, complex(z)]
    out = defaultdict(set)
    for i in range(3):
        for j in range(3):
            if i == j:
                continue
            k = 3 - i - j
            e = V[j] - V[i]
            w = (V[k] - V[i]) / e
            L = round(abs(e), 9)
            out[L].add((round(w.real, 12), round(w.imag, 12)))
            out[L].add((round(w.real, 12), round(-w.imag, 12)))
    return {L: [complex(a, b) for a, b in ws] for L, ws in out.items()}


def propose(pts, col, PL, Rmax=None):
    """Vectorised. Return list of [point, blocked-colour bitmask, multiplicity]."""
    tree = cKDTree(np.c_[pts.real, pts.imag])
    R_all = []; B_all = []
    for L, ws in PL.items():
        pr = tree.query_pairs(L + 1e-6, output_type='ndarray')
        if len(pr) == 0:
            continue
        dd = np.abs(pts[pr[:, 0]] - pts[pr[:, 1]])
        pr = pr[np.abs(dd - L) < 1e-7]
        pr = np.r_[pr, pr[:, ::-1]]
        p = pts[pr[:, 0]]; q = pts[pr[:, 1]]
        same = col[pr[:, 0]] == col[pr[:, 1]]
        bits = np.where(same, 1 << col[pr[:, 0]].astype(np.int64), 0)
        for w in ws:
            r = p + (q - p) * w
            R_all.append(r); B_all.append(bits)
    if not R_all:
        return []
    r = np.concatenate(R_all); bits = np.concatenate(B_all)
    if Rmax is not None:
        ok = np.abs(r) <= Rmax
        r = r[ok]; bits = bits[ok]
    dist, _ = tree.query(np.c_[r.real, r.imag], k=1)
    new = dist > 1e-7
    r = r[new]; bits = bits[new]
    if len(r) == 0:
        return []
    keys = np.round(np.c_[r.real, r.imag] * 1e7).astype(np.int64)
    uk, first, inv = np.unique(keys, axis=0, return_index=True, return_inverse=True)
    inv = inv.ravel()
    mult = np.bincount(inv)
    bm = np.zeros(len(uk), np.int64)
    for c in range(3):
        has = np.bincount(inv, weights=((bits >> c) & 1).astype(float)) > 0
        bm |= (has.astype(np.int64) << c)
    pts_new = r[first]
    return [[x, int(b), int(m)] for x, b, m in zip(pts_new, bm, mult)]


def run(z, k=3, seed_pts=None, rounds=60, batch=200, maxpts=30000, Rmax=None,
        timeout=300, verbose=True, log=None, mode='blocked', lam=3.0):
    PL = placements(z)
    pts = np.array(seed_pts if seed_pts is not None else [0, 1, complex(z)], dtype=complex)
    hist = []
    for it in range(rounds):
        t = time.time()
        E = find_copies(pts, z)
        kv, Ep = prune_degree(len(pts), E, k)
        if log:
            np.save(log, pts)
        if len(Ep):
            st, colk = solve(len(kv), Ep, k, timeout=timeout)
        else:
            st, colk = 'SAT', np.zeros(0, int)
        if st != 'SAT':
            hist.append(dict(it=it, n=len(pts), e=len(E), core=len(kv), st=st))
            if verbose:
                print(f'it {it}: n={len(pts)} e={len(E)} core={len(kv)} {st}', flush=True)
            return pts, E, st, hist
        # extend colouring greedily to non-core vertices
        col = -np.ones(len(pts), int)
        col[kv] = colk
        col = extend_colouring(len(pts), E, col, k)
        assert check_colouring(col, E) == 0
        cand = propose(pts, col, PL, Rmax)
        if not cand:
            break
        items = cand
        nb = np.array([bin(b).count('1') for _, b, _ in items])
        mult = np.array([m for _, _, m in items])
        if mode == 'blocked':
            order = np.lexsort((-mult, -nb))
        else:
            order = np.argsort(-(mult + lam * nb), kind='stable')
        chosen = [items[i][0] for i in order[:batch]]
        hist.append(dict(it=it, n=len(pts), e=len(E), core=len(kv), st=st,
                         ncand=len(items), maxblocked=int(nb.max()), nfull=int((nb == k).sum())))
        if verbose:
            print(f'it {it}: n={len(pts)} e={len(E)} core={len(kv)} SAT cands={len(items)} '
                  f'fullblocked={int((nb == k).sum())} maxmult={mult.max()} t={time.time() - t:.1f}', flush=True)
        pts = np.r_[pts, np.array(chosen)]
        if len(pts) > maxpts:
            break
    return pts, find_copies(pts, z), 'SAT', hist


def extend_colouring(n, E, col, k):
    """Colour the peeled (non-core) vertices in reverse peeling order; each had
    < k live edges when peeled, so a free colour always exists."""
    E = np.asarray(E, dtype=np.int64).reshape(-1, 3)
    inc = defaultdict(list)
    for idx, e in enumerate(E.tolist()):
        for v in e:
            inc[v].append(idx)
    alive_e = np.ones(len(E), bool)
    unc = set(int(v) for v in np.nonzero(col < 0)[0])
    deg = defaultdict(int)
    for idx, e in enumerate(E.tolist()):
        for v in e:
            deg[v] += 1
    order = []
    stack = [v for v in unc if deg[v] < k]
    removed = set()
    while stack:
        v = stack.pop()
        if v in removed:
            continue
        removed.add(v); order.append(v)
        for idx in inc[v]:
            if alive_e[idx]:
                alive_e[idx] = False
                for u in E[idx]:
                    u = int(u)
                    deg[u] -= 1
                    if u in unc and u not in removed and deg[u] < k:
                        stack.append(u)
    assert len(order) == len(unc), (len(order), len(unc))
    for v in reversed(order):
        bad = set()
        for idx in inc[v]:
            o = [int(u) for u in E[idx] if u != v]
            if col[o[0]] >= 0 and col[o[0]] == col[o[1]]:
                bad.add(int(col[o[0]]))
        free = [c for c in range(k) if c not in bad]
        col[v] = free[0]
    return col
