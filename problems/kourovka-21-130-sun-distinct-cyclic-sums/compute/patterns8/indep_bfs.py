"""Independent orbit enumeration of closed consistent patterns (no code shared with enum.c).
 - closure / consistency: exact realisation of Z^n / span_Z(P) (Smith form, realise.snf_V), 2-parts dropped
   (Z[1/2]-module), free part kept as exact integers; closure(P) = pattern of the realised set computed
   by arithmetic; consistent iff the n images are distinct.
 - isomorphism: nauty (pynauty) certificate of the coloured graph points/edges/relations.
Then compares the set of orbits with enum.c's <orbits.txt> (also via nauty certificates).
usage: python indep_bfs.py n orbits.txt [nproc]
"""
import sys, itertools, time
from multiprocessing import Pool
import pynauty
from realise import snf_V, odd_part

n = int(sys.argv[1])
EDGES = list(itertools.combinations(range(n), 2))
EID = {e: i for i, e in enumerate(EDGES)}
RELS = [(a, b, c, d) for (a, b), (c, d) in itertools.combinations(EDGES, 2) if len({a, b, c, d}) == 4]


def realise_exact(rels):
    M = []
    for (a, b, c, d) in rels:
        v = [0] * n; v[a] += 1; v[b] += 1; v[c] -= 1; v[d] -= 1; M.append(v)
    if M:
        dg, V = snf_V(M, n)
    else:
        dg, V = [], [[int(i == j) for j in range(n)] for i in range(n)]
    mods = [odd_part(dg[i]) if i < len(dg) else 0 for i in range(n)]  # 0 = free (exact integer)
    keep = [i for i in range(n) if mods[i] != 1]
    el = [tuple(V[j][i] % mods[i] if mods[i] else V[j][i] for i in keep) for j in range(n)]
    gm = [mods[i] for i in keep]
    return gm, el


def closure(rels):
    gm, el = realise_exact(rels)
    if len(set(el)) < n:
        return None
    def add(x, y):
        return tuple((a + b) % m if m else a + b for a, b, m in zip(x, y, gm))
    return frozenset(r for r in RELS if add(el[r[0]], el[r[1]]) == add(el[r[2]], el[r[3]]))


def cert(P):
    # vertices: points 0..n-1, edge vertices n..n+NE-1, relation vertices after that
    NE = len(EDGES)
    adj = {v: [] for v in range(n + NE + len(P))}
    for i, (a, b) in enumerate(EDGES):
        adj[n + i] += [a, b]
    for j, (a, b, c, d) in enumerate(sorted(P)):
        adj[n + NE + j] += [n + EID[(a, b)], n + EID[(c, d)]]
    cols = [set(range(n)), set(range(n, n + NE))]
    if P:
        cols.append(set(range(n + NE, n + NE + len(P))))
    g = pynauty.Graph(n + NE + len(P), directed=False, adjacency_dict=adj, vertex_coloring=cols)
    return (len(P), pynauty.certificate(g))


def autsize(P):
    NE = len(EDGES)
    adj = {v: [] for v in range(n + NE + len(P))}
    for i, (a, b) in enumerate(EDGES):
        adj[n + i] += [a, b]
    for j, (a, b, c, d) in enumerate(sorted(P)):
        adj[n + NE + j] += [n + EID[(a, b)], n + EID[(c, d)]]
    cols = [set(range(n)), set(range(n, n + NE))] + ([set(range(n + NE, n + NE + len(P)))] if P else [])
    g = pynauty.Graph(n + NE + len(P), directed=False, adjacency_dict=adj, vertex_coloring=cols)
    gs, ge = pynauty.autgrp(g)[1:3]
    return round(gs * 10 ** ge)


def children(P):
    out = {}
    for r in RELS:
        if r in P:
            continue
        C = closure(list(P) + [r])
        if C is None:
            continue
        out.setdefault(cert(C), C)
    return out


if __name__ == '__main__':
    t0 = time.time()
    nproc = int(sys.argv[3]) if len(sys.argv) > 3 else 4
    seen = {cert(frozenset()): frozenset()}
    maximal = set()
    frontier = [frozenset()]
    with Pool(nproc) as pool:
        while frontier:
            new = []
            for P, ch in zip(frontier, pool.map(children, frontier, chunksize=4)):
                if not ch:
                    maximal.add(cert(P))
                for k, C in ch.items():
                    if k not in seen:
                        seen[k] = C; new.append(C)
            frontier = new
    import math
    tot = sum(math.factorial(n) // autsize(P) for P in seen.values())
    totmax = sum(math.factorial(n) // autsize(seen[k]) for k in maximal)
    print(f"indep n={n}: orbits={len(seen)} labelled={tot} maximal_orbits={len(maximal)} labelled_maximal={totmax} time={time.time()-t0:.0f}s")
    # compare with enum.c output
    lines = open(sys.argv[2]).read().splitlines()[1:]
    theirs = {}
    for l in lines:
        p = l.split()
        P = frozenset(tuple(map(int, t)) for t in p[4:])
        theirs[cert(P)] = (int(p[1]), int(p[3]), P)
    same = set(theirs) == set(seen)
    mx_ok = all((k in maximal) == bool(v[1]) for k, v in theirs.items())
    aut_ok = all(autsize(v[2]) == v[0] for v in theirs.values())
    print(f"compare with {sys.argv[2]}: same orbit set={same} (enum.c {len(theirs)} vs indep {len(seen)}), maximal flags agree={mx_ok}, |Aut| agree={aut_ok}")
