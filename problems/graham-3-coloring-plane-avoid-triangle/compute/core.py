"""Core machinery: congruent copies of a triangle in a finite planar point set,
3-uniform hypergraph, SAT-based k-colourability.

Points are complex numbers (float) for SEARCH ONLY (heuristic, tolerance TOL).
Any UNSAT witness must be re-verified exactly with exact.py.

Triangle T is normalised as vertices (0, 1, z) (complex z, Im z != 0 or degenerate).
A congruent copy of T in P is a triple {p, q, r} with p,q,r in P and
{p,q,r} = {a + u*0, a + u*1, a + u*w} with |u|=1, w in {z, conj z}.
All copies are found by: for every ordered pair (p,q) with |q-p| = 1 (the side
of T that has length 1), r = p + (q-p)*z  or  p + (q-p)*conj(z).
That enumerates every copy (the side of length 1 must map to some pair).
"""
import numpy as np
from scipy.spatial import cKDTree
import threading, time

TOL = 1e-9


def dedupe_points(pts, tol=1e-7):
    pts = np.asarray(pts, dtype=complex)
    if len(pts) == 0:
        return pts
    xy = np.c_[pts.real, pts.imag]
    tree = cKDTree(xy)
    pairs = tree.query_pairs(tol, output_type='ndarray')
    keep = np.ones(len(pts), bool)
    # union-find-lite: drop the larger index of each close pair
    for i, j in pairs:
        if keep[i] and keep[j]:
            keep[max(i, j)] = False
    return pts[keep]


def find_copies(pts, z, tol=TOL, unit=1.0):
    """Return array of sorted index triples (i<j<k) of congruent copies of
    triangle (0, unit, unit*z) in pts. Float heuristic."""
    pts = np.asarray(pts, dtype=complex)
    xy = np.c_[pts.real, pts.imag]
    tree = cKDTree(xy)
    pairs = tree.query_pairs(unit + 1e-6, output_type='ndarray')
    if len(pairs) == 0:
        return np.zeros((0, 3), dtype=np.int64)
    d = np.abs(pts[pairs[:, 1]] - pts[pairs[:, 0]])
    pairs = pairs[np.abs(d - unit) < 1e-7]
    if len(pairs) == 0:
        return np.zeros((0, 3), dtype=np.int64)
    # both orientations of each pair
    P = np.r_[pairs, pairs[:, ::-1]]
    p = pts[P[:, 0]]; q = pts[P[:, 1]]
    out = []
    for w in {complex(z), complex(z).conjugate()}:
        r = p + (q - p) * w
        dist, idx = tree.query(np.c_[r.real, r.imag], k=1)
        ok = dist < 1e-7
        tri = np.c_[P[ok], idx[ok]]
        out.append(tri)
    tri = np.vstack(out)
    tri = np.sort(tri, axis=1)
    # remove degenerate (repeated index) triples
    tri = tri[(tri[:, 0] != tri[:, 1]) & (tri[:, 1] != tri[:, 2])]
    tri = np.unique(tri, axis=0)
    return tri


def cnf_colouring(n, edges, k=3, symbreak=True):
    """Variables x_{v,c} = v*k + c + 1. Clauses: each vertex >=1 colour,
    each edge not monochromatic for each colour."""
    cls = []
    for v in range(n):
        cls.append([v * k + c + 1 for c in range(k)])
    for (a, b, c_) in np.asarray(edges, dtype=np.int64).tolist():
        for c in range(k):
            cls.append([-(a * k + c + 1), -(b * k + c + 1), -(c_ * k + c + 1)])
    if symbreak and len(edges):
        # colour-permutation symmetry: vertex edges[0][0] gets colour 0
        a = int(edges[0][0])
        cls.append([a * k + 1])
    return cls


def solve(n, edges, k=3, timeout=60, solver='cadical195', symbreak=True,
          proof=False, assumptions=()):
    """Return (status, model_colours or None). status in {'SAT','UNSAT','UNKNOWN'}"""
    from pysat.solvers import Solver
    cls = cnf_colouring(n, edges, k, symbreak)
    kw = {}
    if proof:
        kw['with_proof'] = True
    s = Solver(name=solver, bootstrap_with=cls, **kw)
    timer = None
    # NOTE: pysat's CaDiCaL does not support interrupt(); for cadical* the
    # timeout is ignored (solve runs to completion). Glucose/MiniSat honour it.
    if timeout and not solver.startswith('cadical'):
        timer = threading.Timer(timeout, lambda: s.interrupt())
        timer.start()
    try:
        r = s.solve_limited(assumptions=list(assumptions), expect_interrupt=True)
    finally:
        if timer:
            timer.cancel()
    if r is None:
        s.delete(); return 'UNKNOWN', None
    if r:
        m = s.get_model()
        col = np.full(n, -1)
        for lit in m:
            if lit > 0:
                v, c = divmod(lit - 1, k)
                if v < n and col[v] < 0:
                    col[v] = c
        s.delete()
        return 'SAT', col
    pr = s.get_proof() if proof else None
    s.delete()
    return 'UNSAT', pr


def check_colouring(col, edges):
    col = np.asarray(col)
    e = np.asarray(edges)
    if len(e) == 0:
        return 0
    mono = (col[e[:, 0]] == col[e[:, 1]]) & (col[e[:, 1]] == col[e[:, 2]])
    return int(mono.sum())


def prune_degree(n, edges, k=3):
    """Iteratively remove vertices lying in < k... For k-colourability of a
    3-uniform hypergraph, a vertex in at most (k-1) edges can always be
    coloured last (each edge forbids at most one colour for it). Remove them.
    Returns (kept_vertex_indices, reindexed_edges)."""
    edges = np.asarray(edges, dtype=np.int64)
    alive_v = np.ones(n, bool)
    alive_e = np.ones(len(edges), bool)
    while True:
        deg = np.bincount(edges[alive_e].ravel(), minlength=n)
        low = alive_v & (deg < k)
        if not low.any():
            break
        alive_v &= ~low
        alive_e &= alive_v[edges].all(axis=1)
    keep = np.nonzero(alive_v)[0]
    remap = -np.ones(n, np.int64); remap[keep] = np.arange(len(keep))
    return keep, remap[edges[alive_e]]


def minimize_unsat(n, edges, k=3, timeout=60, solver='cadical195', verbose=False):
    """Greedy vertex deletion keeping UNSAT. Returns kept vertex list."""
    keep = list(range(n))
    import random
    order = list(range(n)); random.shuffle(order)
    E = np.asarray(edges)
    keepset = np.ones(n, bool)
    for v in order:
        if not keepset[v]:
            continue
        keepset[v] = False
        sub = E[keepset[E].all(axis=1)]
        kv, sube = prune_degree(n, sub, k)
        st, _ = solve(n, sube_to_full(kv, sube, n), k, timeout, solver)
        if st == 'UNSAT':
            keepset[:] = False; keepset[kv] = True
            if verbose:
                print('removed', v, 'now', keepset.sum(), flush=True)
        else:
            keepset[v] = True
    return np.nonzero(keepset)[0]


def sube_to_full(kv, sube, n):
    return kv[sube] if len(sube) else sube


def graph_3col(pts, ell, k=3, timeout=60):
    """Is the distance-ell graph on pts k-colourable? (float heuristic)"""
    from pysat.solvers import Solver
    pts = np.asarray(pts, dtype=complex)
    tree = cKDTree(np.c_[pts.real, pts.imag])
    pr = tree.query_pairs(ell + 1e-6, output_type='ndarray')
    if len(pr) == 0:
        return 'SAT', 0
    d = np.abs(pts[pr[:, 0]] - pts[pr[:, 1]])
    pr = pr[np.abs(d - ell) < 1e-7]
    n = len(pts)
    cls = [[v * k + c + 1 for c in range(k)] for v in range(n)]
    for a, b in pr.tolist():
        for c in range(k):
            cls.append([-(a * k + c + 1), -(b * k + c + 1)])
    s = Solver(name='cadical195', bootstrap_with=cls)
    timer = threading.Timer(timeout, lambda: s.interrupt()); timer.start()
    r = s.solve_limited(expect_interrupt=True); timer.cancel(); s.delete()
    return {True: 'SAT', False: 'UNSAT', None: 'UNKNOWN'}[r], len(pr)


def forced_pairs(n, edges, k=3, nsol=24, timeout=20, maxq=5000, rng=None):
    """Find vertex pairs whose colours are forced equal / forced unequal in every
    proper (no monochromatic edge) k-colouring.  Returns (eq_pairs, neq_pairs)
    restricted to vertices lying in edges.  Sampling + exact SAT queries."""
    from pysat.solvers import Solver
    rng = rng or np.random.default_rng(0)
    cls = cnf_colouring(n, edges, k, symbreak=False)
    s = Solver(name='cadical195', bootstrap_with=cls)
    sols = []
    for t in range(nsol):
        ass = []
        sub = rng.choice(n, size=max(1, n // 30), replace=False)
        for v in sub:
            ass.append(int(v * k + rng.integers(k) + 1))
        r = s.solve(assumptions=ass)
        if not r:
            r = s.solve()
        if not r:
            s.delete(); return None
        m = np.array(s.get_model()[:n * k]) > 0
        m = m.reshape(n, k)
        col = np.argmax(m, axis=1)
        sols.append(col)
    S = np.array(sols)  # nsol x n
    V = np.unique(np.asarray(edges).ravel())
    Sv = S[:, V]
    # candidate forced-unequal: never equal in samples ; forced-equal: always equal
    eqmat = np.ones((len(V), len(V)), bool); neqmat = np.ones((len(V), len(V)), bool)
    for row in Sv:
        same = row[:, None] == row[None, :]
        eqmat &= same; neqmat &= ~same
    iu = np.triu_indices(len(V), 1)
    ce = [(V[i], V[j]) for i, j in zip(*iu) if eqmat[i, j]]
    cn = [(V[i], V[j]) for i, j in zip(*iu) if neqmat[i, j]]
    feq, fneq = [], []
    q = 0
    for (p, r) in cn[:maxq]:
        q += 1
        if not s.solve(assumptions=[int(p * k + 1), int(r * k + 1)]):
            fneq.append((int(p), int(r)))
    for (p, r) in ce[:maxq]:
        if not s.solve(assumptions=[int(p * k + 1), int(r * k + 2)]):
            feq.append((int(p), int(r)))
    s.delete()
    return feq, fneq, len(ce), len(cn)
