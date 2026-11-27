"""Exact SAT search: does a counterexample to Salia's conjecture exist with |A|=n and at most m B-vertices?
Rows r=0..m-1 are B-vertices, a[r][x]=1 iff x in N(b_r) (rows of size <=1 allowed = 'unused').
  dHp:   for every S,|S|>=2: #{r : |row_r & S|>=2} >= |S|
  no rainbow Ham cycle: for EVERY Ham cycle C of K_n (all (n-1)!/2 added up front) there is a Hall
         violator F <= E(C):  #{r : row_r contains an edge of F} <= |F|-1.
  symmetry breaking: rows lex-nonincreasing and columns lex-nonincreasing (double-lex; valid since the
         problem is invariant under permuting B-vertices and permuting A).
Usage: python rows_sat.py n m [--solver cadical195]
Output: UNSAT (=> no counterexample with |B|<=m), or SAT with the instance (then verified separately).
"""
import sys, time, itertools, json, argparse
from pysat.solvers import Solver
ap = argparse.ArgumentParser()
ap.add_argument('n', type=int); ap.add_argument('m', type=int)
ap.add_argument('--solver', default='cadical195')
ap.add_argument('--nolex', action='store_true')
ap.add_argument('--skipsize', type=int, default=-1, help='TEST ONLY: drop dHp for |S|==k')
args = ap.parse_args()
n, m = args.n, args.m
t0 = time.time()
pc = lambda x: bin(x).count('1')
nv = [0]
def new():
    nv[0] += 1; return nv[0]
cls = []
add = cls.append
a = [[new() for x in range(n)] for r in range(m)]

def atleast(lits, k):
    if k <= 0: return
    if len(lits) < k: add([]); return
    prev = None
    for l in lits:
        cur = [new() for c in range(k)]
        for c in range(k):
            pcv = prev[c] if prev else None
            add([-cur[c]] + ([pcv] if pcv else []) + [l])
            if c > 0:
                pm = prev[c - 1] if prev else None
                add([-cur[c]] + ([pcv] if pcv else []) + ([pm] if pm else []))
        prev = cur
    add([prev[k - 1]])

def atmost(lits, k):
    prev = None
    for l in lits:
        cur = [new() for c in range(k + 1)]
        for c in range(k + 1):
            if c == 0: add([-l, cur[0]])
            elif prev: add([-l, -prev[c - 1], cur[c]])
            if prev: add([-prev[c], cur[c]])
        prev = cur
    add([-prev[k]])

def lex_geq(X, Y):
    """X >=_lex Y for boolean vectors (X[0] most significant)."""
    # e_i: X[:i]==Y[:i]
    eq = None
    for i in range(len(X)):
        x, y = X[i], Y[i]
        # if eq (prefix equal) then x >= y : not(eq) or x or not y
        add(([-eq] if eq else []) + [x, -y])
        if i < len(X) - 1:
            e2 = new()
            # e2 -> eq and (x == y)
            if eq: add([-e2, eq])
            add([-e2, -x, y]); add([-e2, x, -y])
            # eq and x==y -> e2
            add(([-eq] if eq else []) + [-x, -y, e2]); add(([-eq] if eq else []) + [x, y, e2])
            eq = e2

# dHp
for S in range(1 << n):
    if pc(S) < 2 or pc(S) == args.skipsize: continue
    els = [x for x in range(n) if S >> x & 1]
    ps = []
    for r in range(m):
        p = new(); ps.append(p)
        add([-p] + [a[r][x] for x in els])
        for x in els: add([-p] + [a[r][y] for y in els if y != x])
    atleast(ps, len(els))
# Ham cycles
nc = 0
for perm in itertools.permutations(range(1, n)):
    if perm[0] > perm[-1]: continue
    cyc = (0,) + perm; nc += 1
    xs = []; ys = [new() for r in range(m)]
    for i in range(n):
        u, v = cyc[i], cyc[(i + 1) % n]
        xe = new(); xs.append(xe)
        for r in range(m): add([-xe, -a[r][u], -a[r][v], ys[r]])
    atmost(ys + [-x for x in xs], n - 1)
if not args.nolex:
    for r in range(m - 1): lex_geq(a[r], a[r + 1])
    cols = [[a[r][x] for r in range(m)] for x in range(n)]
    for x in range(n - 1): lex_geq(cols[x], cols[x + 1])
print(f'n={n} m={m} cycles={nc} vars={nv[0]} clauses={len(cls)} build={time.time()-t0:.1f}s', flush=True)
s = Solver(name=args.solver, bootstrap_with=cls)
del cls
r = s.solve()
if r:
    model = set(l for l in s.get_model() if l > 0)
    rows = [[x for x in range(n) if a[r][x] in model] for r in range(m)]
    print('SAT', json.dumps(rows), flush=True)
    json.dump({'n': n, 'B': rows}, open(f'cex_rows_n{n}_m{m}.json', 'w'))
else:
    print('UNSAT', flush=True)
print(f'total {time.time()-t0:.1f}s', flush=True)
