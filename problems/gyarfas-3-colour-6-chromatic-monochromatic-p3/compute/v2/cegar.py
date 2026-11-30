"""CEGAR search for a minimal counterexample on exactly n vertices.

A minimal counterexample G (fewest vertices, then edges) to Gyarfas' question is 6-critical and
E(G)=E0+E1+E2 (disjoint) with each (V,Ei) P3-free (no path with 3 edges) = disjoint union of stars
and triangles.  Necessary conditions encoded (all invariant under vertex permutations):
  * each class P3-free; classes edge-disjoint;
  * min degree >= 5 (criticality);
  * |E| >= KY(n) = ceil((28n-18)/10)  (Kostochka-Yancey 2014, k=6);
  * no vertex v dominated by a non-neighbour u (N(v) subset of N(u)) (criticality);
  * K6-free (implied by decomposability, added as redundant clauses);
  * WLOG class 0 has the most edges, i.e. fewest star components s0; class 0 is fixed to a canonical
    labelled star+triangle forest F0; classes 1,2 have <= |E(F0)| edges.
  * lex-leader symmetry breaking for generators of Aut(F0) x (swap classes 1,2)  (sound: see report).
Loop: SAT -> candidate G; exact 5-colouring test (SAT); if 5-colourable with colouring f, add
clause OR_{u<v, f(u)=f(v)} e_uv (every non-5-colourable graph satisfies it).  UNSAT => no minimal
counterexample on n vertices with this F0.
usage: python cegar.py n [maxiters] [only_type_index]"""
import sys, itertools, time, json
from pysat.solvers import Solver
from pysat.card import CardEnc, EncType
from pysat.formula import IDPool

import os
KT = int(os.environ.get('KTARGET', '6'))   # target chromatic number (6 = the real problem; 5 = positive control)
def KY(n, k=None):
    k = KT if k is None else k
    return -((-((k+1)*(k-2)*n - k*(k-3)))//(2*(k-1)))

def partitions(m, k, maxpart=None):
    """partitions of m into exactly k positive parts, non-increasing"""
    if maxpart is None: maxpart = m
    if k == 0:
        if m == 0: yield []
        return
    for p in range(min(m - (k - 1), maxpart), 0, -1):
        for rest in partitions(m - p, k - 1, p): yield [p] + rest

def class0_types(n):
    Smax = 3*n - KY(n)
    out = []
    for s0 in range(0, Smax//3 + 1):
        for t in range(n//3, -1, -1):
            rem = n - 3*t
            if s0 == 0:
                if rem == 0: out.append((t, []))
                continue
            for p in partitions(rem, s0): out.append((t, p))
    return out

def build_F0(n, t, stars):
    """vertices 0..3t-1 triangles; then stars (vertex counts), centre first. returns edges, generators"""
    E = []; gens = []; v = 0; tris = []
    for i in range(t):
        a, b, c = v, v+1, v+2; v += 3; tris.append((a, b, c))
        E += [(a, b), (a, c), (b, c)]
        gens += [{a: b, b: a}, {b: c, c: b}]
    for i in range(len(tris)-1):
        A, B = tris[i], tris[i+1]; g = {}
        for x, y in zip(A, B): g[x] = y; g[y] = x
        gens.append(g)
    starlist = []
    for k in stars:
        vs = list(range(v, v+k)); v += k; starlist.append(vs)
        E += [(vs[0], w) for w in vs[1:]]
        for i in range(1, k-1): gens.append({vs[i]: vs[i+1], vs[i+1]: vs[i]})
        if k == 2: gens.append({vs[0]: vs[1], vs[1]: vs[0]})
    for i in range(len(starlist)-1):
        A, B = starlist[i], starlist[i+1]
        if len(A) == len(B):
            g = {}
            for x, y in zip(A, B): g[x] = y; g[y] = x
            gens.append(g)
    assert v == n
    return E, gens

def five_colouring(n, adj, balanced=True):
    """return list colour or None. tries a balanced (class size <= ceil(n/5)) colouring first."""
    k = KT - 1
    var = lambda x, c: x*k + c + 1
    base = [[var(x, c) for c in range(k)] for x in range(n)]
    base += [[-var(a, c), -var(b, c)] for a in range(n) for b in adj[a] if a < b for c in range(k)]
    tries = [True, False] if balanced else [False]
    for bal in tries:
        cl = list(base); top = n*k
        if bal:
            cap = -(-n//k)
            for c in range(k):
                enc = CardEnc.atmost([var(x, c) for x in range(n)], bound=cap, top_id=top, encoding=EncType.seqcounter)
                cl += enc.clauses; top = max(top, enc.nv)
        with Solver(name='cd15', bootstrap_with=cl) as S:
            if S.solve():
                m = set(l for l in S.get_model() if l > 0)
                return [next(c for c in range(k) if var(x, c) in m) for x in range(n)]
    return None

def run_type(n, t, stars, maxiters, log):
    pool = IDPool()
    pairs = list(itertools.combinations(range(n), 2))
    X = {(c, p): pool.id(('x', c, p)) for c in range(3) for p in pairs}
    Ev = {p: pool.id(('e', p)) for p in pairs}
    key = lambda u, v: (u, v) if u < v else (v, u)
    cl = []
    F0, gens = build_F0(n, t, stars)
    F0s = set(F0)
    for p in pairs:
        cl.append([X[(0, p)]] if p in F0s else [-X[(0, p)]])
        cl.append([-Ev[p]] + [X[(c, p)] for c in range(3)])
        for c in range(3): cl.append([Ev[p], -X[(c, p)]])
        for c, d in ((0, 1), (0, 2), (1, 2)): cl.append([-X[(c, p)], -X[(d, p)]])
    # P3-free per class (classes 1,2; class 0 fixed and P3-free by construction)
    for c in (1, 2):
        for b, cc in itertools.permutations(range(n), 2):
            if b > cc: continue
            for a in range(n):
                if a in (b, cc): continue
                for d in range(n):
                    if d in (a, b, cc): continue
                    cl.append([-X[(c, key(a, b))], -X[(c, (b, cc))], -X[(c, key(cc, d))]])
    # min degree >= 5
    for v in range(n):
        enc = CardEnc.atleast([Ev[key(v, u)] for u in range(n) if u != v], bound=KT-1, vpool=pool, encoding=EncType.seqcounter)
        cl += enc.clauses
    # total edges >= KY
    enc = CardEnc.atleast([Ev[p] for p in pairs], bound=KY(n), vpool=pool, encoding=EncType.totalizer); cl += enc.clauses
    e0 = len(F0)
    for c in (1, 2):
        enc = CardEnc.atmost([X[(c, p)] for p in pairs], bound=e0, vpool=pool, encoding=EncType.totalizer); cl += enc.clauses
    # K6-free
    for S6 in itertools.combinations(range(n), 6):
        cl.append([-Ev[p] for p in itertools.combinations(S6, 2)])
    # no domination: for v != u, uv non-edge => exists w: vw edge, uw non-edge
    for v in range(n):
        for u in range(n):
            if u == v: continue
            lits = [Ev[key(u, v)]]
            for w in range(n):
                if w in (u, v): continue
                y = pool.id(('dom', v, u, w))
                cl += [[-y, Ev[key(v, w)]], [-y, -Ev[key(u, w)]]]
                lits.append(y)
            cl.append(lits)
    # lex-leader symmetry breaking
    order = [(c, p) for p in pairs for c in (1, 2)]
    def lex(perm_vertex, swap_cls):
        V = []; W = []
        for (c, p) in order:
            u, v = p
            u2, v2 = perm_vertex.get(u, u), perm_vertex.get(v, v)
            c2 = (3 - c) if swap_cls else c
            V.append(X[(c, p)]); W.append(X[(c2, key(u2, v2))])
        eq = None; out = []
        for a, b in zip(V, W):
            if a == b: continue
            pre = [] if eq is None else [-eq]
            out.append(pre + [-a, b])
            ne = pool.id(('lex', len(pool.obj2id), a, b))
            out.append(pre + [-a, -b, ne]); out.append(pre + [a, b, ne])
            eq = ne
        return out
    for g in gens: cl += lex(g, False)
    cl += lex({}, True)
    S = Solver(name='cd15', bootstrap_with=cl)
    it = 0; t0 = time.time()
    while True:
        if maxiters and it >= maxiters:
            S.delete(); return ('LIMIT', it, time.time()-t0, None)
        if not S.solve():
            S.delete(); return ('UNSAT', it, time.time()-t0, None)
        m = set(l for l in S.get_model() if l > 0)
        adj = [[] for _ in range(n)]
        for p in pairs:
            if Ev[p] in m: adj[p[0]].append(p[1]); adj[p[1]].append(p[0])
        f = five_colouring(n, adj)  # (KT-1)-colouring
        it += 1
        if f is None:
            classes = [[list(p) for p in pairs if X[(c, p)] in m] for c in range(3)]
            S.delete(); return ('FOUND', it, time.time()-t0, classes)
        S.add_clause([Ev[p] for p in pairs if f[p[0]] == f[p[1]]])
        if it % 2000 == 0:
            print(f'   n={n} type t={t} stars={stars} iter {it} {time.time()-t0:.0f}s', file=log, flush=True)

if __name__ == '__main__':
    n = int(sys.argv[1]); maxit = int(sys.argv[2]) if len(sys.argv) > 2 else 0
    only = int(sys.argv[3]) if len(sys.argv) > 3 else None
    types = class0_types(n)
    print(f'KTARGET={KT} n={n} KY={KY(n)} Smax={3*n-KY(n)} class-0 types: {len(types)}', flush=True)
    for i, (t, stars) in enumerate(types):
        if only is not None and i != only: continue
        res = run_type(n, t, stars, maxit, sys.stdout)
        print(f'n={n} type#{i} triangles={t} stars(vertex counts)={stars} -> {res[0]} iters={res[1]} time={res[2]:.1f}s', flush=True)
        if res[0] == 'FOUND':
            json.dump({'n': n, 'classes': res[3]}, open(f'out/FOUND_K{KT}_n{n}_type{i}.json', 'w'))
