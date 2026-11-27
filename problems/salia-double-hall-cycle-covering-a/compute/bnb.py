"""Branch-and-bound over Hall violators for Salia's double-Hall conjecture at |A|=n.

Variables: mult_t in {0..n} for every type t (subset of [n], |t|>=2).   [mult<=n WLOG: see report]
dHp rows:  for all S,|S|>=2:  sum_{t:|t&S|>=2} mult_t >= |S|.
For a set F of pairs (edges of K_n), T(F) = types containing some edge of F; F is a *violator* iff
  sum_{t in T(F)} mult_t <= |F|-1   (Hall's condition fails for F).
A Ham cycle C has an SDR (rainbow, i.e. a 2n-cycle in G) iff no F <= E(C) is a violator (Hall).
Node = set of linear constraints (violator: <= |F|-1 ; non-violator: >= |F|).
At a node: solve ILP (min sum mult) -> integer point x.  If infeasible: prune.  If x has no rainbow
Ham cycle: COUNTEREXAMPLE.  Else pick a rainbow Ham cycle C of x, list subsets F_1,F_2,... of E(C)
with |F|>=3 sorted by size (|F|<=2 can never be violators under dHp: every pair lies in >=2 b's).
Child i:  F_i violator, F_1..F_{i-1} non-violators.  (Complete: any instance in the node with C
non-rainbow lies in child i for i = first index of a violator; disjoint.)  Children whose LP relaxation
is infeasible are pruned.  Cycle C chosen among (a sample of) rainbow cycles of x minimising #LP-feasible children.
Usage: python bnb.py n [--sample K] [--seed s]
"""
import sys, time, itertools, json, argparse, random
import numpy as np
from scipy.optimize import milp, LinearConstraint, Bounds, linprog
from scipy.sparse import csr_matrix, vstack
ap = argparse.ArgumentParser()
ap.add_argument('n', type=int)
ap.add_argument('--sample', type=int, default=8)
ap.add_argument('--seed', type=int, default=1)
ap.add_argument('--maxnodes', type=int, default=10**9)
ap.add_argument('--skipsize', type=int, default=-1, help='TEST ONLY: drop dHp rows with |S|==k')
args = ap.parse_args()
n = args.n; random.seed(args.seed)
pc = lambda x: bin(x).count('1')
types = [t for t in range(1 << n) if pc(t) >= 2]
tidx = {t: i for i, t in enumerate(types)}
NT = len(types)
HC = []
for p in itertools.permutations(range(1, n)):
    if p[0] < p[-1]:
        cyc = (0,) + p
        HC.append(tuple((1 << cyc[i]) | (1 << cyc[(i + 1) % n]) for i in range(n)))
# dHp
rows = []; lb = []
for S in range(1 << n):
    if pc(S) < 2 or pc(S) == args.skipsize: continue
    rows.append(np.array([1.0 if pc(t & S) >= 2 else 0.0 for t in types])); lb.append(pc(S))
A0 = np.array(rows); lb0 = np.array(lb, float)
def TF(F):
    v = np.zeros(NT)
    for i, t in enumerate(types):
        if any((t & e) == e for e in F): v[i] = 1.0
    return v
TFcache = {}
def tf(F):
    if F not in TFcache: TFcache[F] = TF(F)
    return TFcache[F]

def build(cons):
    """cons: list of (F, kind) kind='V' violator (<=|F|-1) or 'N' non-violator (>=|F|)."""
    A = [A0]; lo = [lb0]; hi = [np.full(len(lb0), np.inf)]
    if cons:
        A.append(np.array([tf(F) for F, k in cons]))
        lo.append(np.array([len(F) if k == 'N' else -np.inf for F, k in cons], float))
        hi.append(np.array([len(F) - 1 if k == 'V' else np.inf for F, k in cons], float))
    return np.vstack(A), np.concatenate(lo), np.concatenate(hi)

def lp_feasible(cons):
    A, lo, hi = build(cons)
    # linprog form: A_ub x <= b_ub
    Aub = []; bub = []
    m1 = np.isfinite(hi); m2 = np.isfinite(lo)
    Aub = np.vstack([A[m1], -A[m2]]); bub = np.concatenate([hi[m1], -lo[m2]])
    r = linprog(np.zeros(NT), A_ub=Aub, b_ub=bub, bounds=(0, n), method='highs')
    return r.status == 0

def ilp_point(cons):
    A, lo, hi = build(cons)
    r = milp(np.ones(NT), constraints=LinearConstraint(A, lo, hi), integrality=np.ones(NT), bounds=Bounds(0, n))
    if r.status != 0: return None
    x = np.round(r.x).astype(int)
    return {types[i]: int(x[i]) for i in range(NT) if x[i] > 0}

def rainbow(M, cyc):
    cand = [[t for t in M if (t & e) == e] for e in cyc]
    use = {}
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

def subsets_sorted(cyc):
    out = []
    for k in range(3, n + 1):
        for F in itertools.combinations(cyc, k): out.append(tuple(sorted(F)))
    return out

stats = {'nodes': 0, 'lp': 0, 'ilp': 0, 'maxdepth': 0}
t0 = time.time()
def node(cons, depth):
    stats['nodes'] += 1; stats['maxdepth'] = max(stats['maxdepth'], depth)
    if stats['nodes'] > args.maxnodes: raise SystemExit('node limit')
    stats['ilp'] += 1
    M = ilp_point(cons)
    if M is None: return False
    R = [c for c in HC if rainbow(M, c)]
    if not R:
        js = [{'set': [x for x in range(n) if t >> x & 1], 'mult': k} for t, k in M.items()]
        print('COUNTEREXAMPLE', json.dumps(js), flush=True)
        json.dump({'n': n, 'B': js}, open(f'cex_bnb_n{n}.json', 'w'))
        return True
    best = None
    for c in random.sample(R, min(args.sample, len(R))):
        Fs = subsets_sorted(c)
        kids = []; prev = []
        for F in Fs:
            stats['lp'] += 1
            if lp_feasible(cons + prev + [(F, 'V')]): kids.append(F)
            prev.append((F, 'N'))
            if best is not None and len(kids) >= len(best[1]): break
        if best is None or len(kids) < len(best[1]): best = (c, kids, Fs)
        if not kids: break
    c, kids, Fs = best
    if stats['nodes'] % 20 == 0 or depth <= 2:
        print(f'node {stats["nodes"]} depth {depth} |cons|={len(cons)} |B|={sum(M.values())} rainbow={len(R)} kids={len(kids)} t={time.time()-t0:.1f}', flush=True)
    kidset = set(kids)
    prev = []
    for F in Fs:
        if F in kidset:
            if node(cons + prev + [(F, 'V')], depth + 1): return True
        prev.append((F, 'N'))
    return False
found = node([], 0)
print(f'n={n} result={"COUNTEREXAMPLE" if found else "NONE (conjecture holds)"} nodes={stats["nodes"]} lp={stats["lp"]} ilp={stats["ilp"]} maxdepth={stats["maxdepth"]} time={time.time()-t0:.1f}s', flush=True)
