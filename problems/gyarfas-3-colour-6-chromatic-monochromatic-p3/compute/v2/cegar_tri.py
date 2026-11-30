"""CEGAR: is there a union of three triangle factors on n vertices (3|n) that is NOT 5-colourable?
(Aharoni et al. EJC 2018 Q1.8 / Garrison Q1; a YES would be a counterexample to Gyarfas' question.)
mode 'lin' : factors pairwise edge-disjoint (G 6-regular);  mode 'gen': factors may share edges.
Factor 0 fixed to {0,1,2},{3,4,5},...; factors 1,2 = SAT variables (each vertex has exactly 2 neighbours
in the factor and the factor is P3-free  <=>  triangle factor).  K6-free clauses (valid: a K6 inside
would yield a P3-free 3-edge-colouring of K6).  Lex-leader symmetry breaking on generators of
Aut(F0) x (swap factors 1,2): sound because the target set is invariant and CEGAR clauses are implied.
usage: python cegar_tri.py n mode [maxiters]"""
import sys, itertools, time, json
from pysat.solvers import Solver
from pysat.card import CardEnc, EncType
from pysat.formula import IDPool
from cegar import five_colouring

def main(n, mode, maxit=0):
    assert n % 3 == 0
    pool = IDPool(); pairs = list(itertools.combinations(range(n), 2))
    key = lambda u, v: (u, v) if u < v else (v, u)
    X = {(c, p): pool.id(('x', c, p)) for c in range(3) for p in pairs}
    Ev = {p: pool.id(('e', p)) for p in pairs}
    F0 = set(); gens = []
    for i in range(n//3):
        a, b, c = 3*i, 3*i+1, 3*i+2; F0 |= {(a, b), (a, c), (b, c)}
        gens += [{a: b, b: a}, {b: c, c: b}]
        if i + 1 < n//3: gens.append({a: a+3, a+3: a, b: b+3, b+3: b, c: c+3, c+3: c})
    cl = []
    for p in pairs:
        cl.append([X[(0, p)]] if p in F0 else [-X[(0, p)]])
        cl.append([-Ev[p]] + [X[(c, p)] for c in range(3)])
        for c in range(3): cl.append([Ev[p], -X[(c, p)]])
        if mode == 'lin':
            for c, d in ((0, 1), (0, 2), (1, 2)): cl.append([-X[(c, p)], -X[(d, p)]])
    for c in (1, 2):
        for v in range(n):
            lits = [X[(c, key(v, u))] for u in range(n) if u != v]
            cl += CardEnc.equals(lits, bound=2, vpool=pool, encoding=EncType.seqcounter).clauses
        for b, cc in pairs:
            for a in range(n):
                if a in (b, cc): continue
                for d in range(n):
                    if d in (a, b, cc): continue
                    cl.append([-X[(c, key(a, b))], -X[(c, (b, cc))], -X[(c, key(cc, d))]])
    for S6 in itertools.combinations(range(n), 6):
        cl.append([-Ev[p] for p in itertools.combinations(S6, 2)])
    order = [(c, p) for p in pairs for c in (1, 2)]
    def lex(pv, sw):
        out = []; eq = None
        for (c, p) in order:
            a = X[(c, p)]; b = X[((3-c) if sw else c, key(pv.get(p[0], p[0]), pv.get(p[1], p[1])))]
            if a == b: continue
            pre = [] if eq is None else [-eq]
            out.append(pre + [-a, b]); ne = pool.id(('lex', len(pool.obj2id)))
            out += [pre + [-a, -b, ne], pre + [a, b, ne]]; eq = ne
        return out
    for g in gens: cl += lex(g, False)
    cl += lex({}, True)
    S = Solver(name='cd15', bootstrap_with=cl); it = 0; t0 = time.time()
    while True:
        if maxit and it >= maxit: return 'LIMIT', it, time.time()-t0, None
        if not S.solve(): return 'UNSAT', it, time.time()-t0, None
        m = set(l for l in S.get_model() if l > 0)
        adj = [[] for _ in range(n)]
        for p in pairs:
            if Ev[p] in m: adj[p[0]].append(p[1]); adj[p[1]].append(p[0])
        f = five_colouring(n, adj); it += 1
        if f is None:
            return 'FOUND', it, time.time()-t0, [[list(p) for p in pairs if X[(c, p)] in m] for c in range(3)]
        S.add_clause([Ev[p] for p in pairs if f[p[0]] == f[p[1]]])
        if it % 5000 == 0: print(f'  n={n} {mode} iter {it} {time.time()-t0:.0f}s', flush=True)

if __name__ == '__main__':
    n = int(sys.argv[1]); mode = sys.argv[2]; mx = int(sys.argv[3]) if len(sys.argv) > 3 else 0
    r = main(n, mode, mx)
    print(f'TRI n={n} mode={mode} -> {r[0]} iters={r[1]} time={r[2]:.1f}s', flush=True)
    if r[0] == 'FOUND': json.dump({'n': n, 'factors': r[3]}, open(f'out/FOUND_tri_{mode}_n{n}.json', 'w'))
