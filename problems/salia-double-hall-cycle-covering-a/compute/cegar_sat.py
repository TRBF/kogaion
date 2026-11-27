"""Incremental-SAT CEGAR (pysat/CaDiCaL) for Salia's double-Hall conjecture at |A|=n.
Same model as cegar.py (see docstring there), multiplicities in unary m[t][j] <=> mult_t >= j, j=1..cap.
Usage: python cegar_sat.py n [--cap C] [--nocrit] [--batch K] [--out log]
"""
import sys, time, itertools, json, argparse
from pysat.solvers import Solver

ap = argparse.ArgumentParser()
ap.add_argument('n', type=int)
ap.add_argument('--cap', type=int, default=None)
ap.add_argument('--nocrit', action='store_true')
ap.add_argument('--batch', type=int, default=50)
ap.add_argument('--out', default=None)
ap.add_argument('--solver', default='cadical195')
ap.add_argument('--maxsize', type=int, default=None, help='HEURISTIC ONLY: restrict |N(b)|<=maxsize')
args = ap.parse_args()
n = args.n; cap = args.cap or n
pc = lambda x: bin(x).count('1')
types = [t for t in range(1 << n) if pc(t) >= 2 and (args.maxsize is None or pc(t) <= args.maxsize)]
Ss = [S for S in range(1 << n) if pc(S) >= 2]
HC = []
for p in itertools.permutations(range(1, n)):
    if p[0] < p[-1]:
        cyc = (0,) + p
        HC.append(tuple((1 << cyc[i]) | (1 << cyc[(i + 1) % n]) for i in range(n)))

nv = [0]
def new():
    nv[0] += 1; return nv[0]
S_ = Solver(name=args.solver)
ncl = [0]
def add(c):
    S_.add_clause(c); ncl[0] += 1

m = {t: [new() for j in range(cap)] for t in types}   # m[t][j-1] : mult>=j
for t in types:
    for j in range(cap - 1): add([-m[t][j + 1], m[t][j]])

def atleast(lits, k):
    """returns nothing; asserts sum(lits)>=k (sequential counter, 'at least' direction only)"""
    if k <= 0: return
    if len(lits) < k: add([]); return
    prev = None  # prev[c] for c=1..k : among first i lits at least c
    for i, l in enumerate(lits):
        cur = [new() for c in range(k)]
        for c in range(k):
            # cur[c] (>= c+1 among first i+1) -> prev[c] or (l and prev[c-1])
            p_c = prev[c] if prev else None
            p_cm1 = (prev[c - 1] if prev else None) if c > 0 else True
            # cur -> p_c or l
            add([-cur[c]] + ([p_c] if p_c else []) + [l])
            # cur -> p_c or p_cm1
            if p_cm1 is True: pass
            else: add([-cur[c]] + ([p_c] if p_c else []) + ([p_cm1] if p_cm1 else []))
        prev = cur
    add([prev[k - 1]])

def atmost_cond(lits, k, guard):
    """guard -> sum(lits) <= k  (sequential counter, 'at most' direction)"""
    # s[c] = among first i at least c+1 true, c=0..k ; forbid s[k]
    prev = None
    for l in lits:
        cur = [new() for c in range(k + 1)]
        for c in range(k + 1):
            # (l and prev[c-1]) -> cur[c] ; prev[c] -> cur[c]
            if c == 0: add([-l, cur[0]])
            elif prev: add([-l, -prev[c - 1], cur[c]])
            if prev: add([-prev[c], cur[c]])
        prev = cur
    if prev: add([-guard, -prev[k]] if guard else [-prev[k]])

def LS(S):
    return [m[t][j] for t in types if pc(t & S) >= 2 for j in range(min(cap, pc(S) + 1))]

for S in Ss:
    lits = [m[t][j] for t in types if pc(t & S) >= 2 for j in range(min(cap, pc(S)))]
    atleast(lits, pc(S))
if not args.nocrit:
    tight = {S: new() for S in Ss}
    for S in Ss:
        atmost_cond(LS(S), pc(S), tight[S])
    for t in types:
        for x in range(n):
            if t >> x & 1:
                add([-m[t][0]] + [tight[S] for S in Ss if (S >> x & 1) and pc(S & t) == 2])
print('base clauses', ncl[0], 'vars', nv[0], flush=True)

def rainbow(M, cyc):
    cand = [[t for t in M if (t & e) == e] for e in cyc]
    use = {}; 
    def aug(i, seen):
        for t in cand[i]:
            if t in seen: continue
            seen.add(t)
            lst = use.setdefault(t, [])
            if len(lst) < M[t]:
                lst.append(i); return True
            for j in list(lst):
                if aug(j, seen):
                    lst.remove(j); lst.append(i); return True
        return False
    return all(aug(i, set()) for i in range(len(cyc)))

added = set()
def add_cycle(ci):
    cyc = HC[ci]
    xs = [new() for _ in range(n)]
    zl = []
    for t in types:
        es = [i for i, e in enumerate(cyc) if (t & e) == e]
        if not es: continue
        y = new()
        for i in es: add([-xs[i], y])
        for j in range(min(cap, n - 1)):
            z = new(); add([z, -y, -m[t][j]]); zl.append(z)
    # sum z + sum(not x) <= n-1
    atmost_cond(zl + [-x for x in xs], n - 1, None)
    added.add(ci)

log = open(args.out, 'w') if args.out else sys.stdout
t0 = time.time(); it = 0
while True:
    it += 1
    ts = time.time()
    r = S_.solve()
    if not r:
        print(f'n={n} UNSAT after {it} iterations, {len(added)} cycle constraints, clauses={ncl[0]}, {time.time()-t0:.1f}s', file=log, flush=True); break
    model = set(l for l in S_.get_model() if l > 0)
    M = {}
    for t in types:
        k = sum(1 for j in range(cap) if m[t][j] in model)
        if k: M[t] = k
    rb = [ci for ci in range(len(HC)) if ci not in added and rainbow(M, HC[ci])]
    assert not [ci for ci in added if rainbow(M, HC[ci])], 'encoding bug'
    if not rb:
        js = [{'set': [x for x in range(n) if t >> x & 1], 'mult': k} for t, k in M.items()]
        print(f'n={n} CANDIDATE COUNTEREXAMPLE it={it}\n' + json.dumps(js), file=log, flush=True)
        json.dump({'n': n, 'B': js}, open(f'cex_n{n}_sat.json', 'w'))
        break
    step = max(1, len(rb) // args.batch)
    for ci in rb[::step][:args.batch]: add_cycle(ci)
    print(f'it={it} |B|={sum(M.values())} types={len(M)} rb={len(rb)} added={len(added)} cl={ncl[0]} solve={time.time()-ts:.1f}s t={time.time()-t0:.1f}s', file=log, flush=True)
