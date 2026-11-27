"""CEGAR search for counterexamples to Salia's double-Hall conjecture on |A| = n.
Instance = multiset of subsets ("types") of [n] of size >= 2, multiplicity mult[t] in 0..n.
Constraints:
  dHp:   for all S, |S|>=2:  sum_{t: |t&S|>=2} mult[t] >= |S|
  crit (optional, valid by edge-minimality, see report): for each type t, x in t:
         mult[t]>=1  =>  OR_{S: x in S, |S&t|==2} tight[S],   tight[S] => count(S) <= |S|
  symmetry breaking (optional): deg(0) >= deg(1) >= ... >= deg(n-1), deg(x)=sum_{t∋x} mult[t]
  lazily: for each Ham cycle C added: C is not rainbow, encoded by a Hall violator F⊆E(C):
         sum_{t covering an edge of F} mult[t] <= |F|-1.
Usage: python cegar.py n [--nocrit] [--nosym] [--batch K] [--workers W]
"""
import sys, time, itertools, json, argparse
from ortools.sat.python import cp_model

ap = argparse.ArgumentParser()
ap.add_argument('n', type=int)
ap.add_argument('--nocrit', action='store_true')
ap.add_argument('--nosym', action='store_true')
ap.add_argument('--batch', type=int, default=30)
ap.add_argument('--workers', type=int, default=8)
ap.add_argument('--out', default=None)
args = ap.parse_args()
n = args.n
FULL = (1 << n) - 1
pc = lambda x: bin(x).count('1')
types = [t for t in range(1 << n) if pc(t) >= 2]
Ss = types
def hamcycles(n):
    res = []
    for p in itertools.permutations(range(1, n)):
        if p[0] < p[-1]:
            cyc = (0,) + p
            res.append(tuple((1 << cyc[i]) | (1 << cyc[(i + 1) % n]) for i in range(n)))
    return res
HC = hamcycles(n)

def rainbow(mult, cyc):
    """bipartite matching edges of cyc -> B-vertices (types with capacity). Return assignment or None."""
    cand = [[t for t in mult if (t & e) == e] for e in cyc]
    use = {}   # type -> list of edge indices assigned
    assign = [None] * len(cyc)
    def aug(i, seen):
        for t in cand[i]:
            if t in seen: continue
            seen.add(t)
            lst = use.setdefault(t, [])
            if len(lst) < mult[t]:
                lst.append(i); assign[i] = t; return True
            for j in list(lst):
                if aug(j, seen):
                    lst.remove(j); lst.append(i); assign[i] = t; return True
        return False
    for i in range(len(cyc)):
        if not aug(i, set()): return None
    return assign

m = cp_model.CpModel()
mult = {t: m.NewIntVar(0, n, f'm{t}') for t in types}
for S in Ss:
    m.Add(sum(mult[t] for t in types if pc(t & S) >= 2) >= pc(S))
if not args.nocrit:
    tight = {}
    for S in Ss:
        tight[S] = m.NewBoolVar(f'T{S}')
        m.Add(sum(mult[t] for t in types if pc(t & S) >= 2) <= pc(S)).OnlyEnforceIf(tight[S])
    for t in types:
        pres = m.NewBoolVar(f'p{t}')
        m.Add(mult[t] >= 1).OnlyEnforceIf(pres)
        m.Add(mult[t] == 0).OnlyEnforceIf(pres.Not())
        for x in range(n):
            if t >> x & 1:
                lits = [tight[S] for S in Ss if (S >> x & 1) and pc(S & t) == 2]
                m.AddBoolOr(lits + [pres.Not()])
if not args.nosym:
    deg = [sum(mult[t] for t in types if t >> x & 1) for x in range(n)]
    for x in range(n - 1):
        m.Add(deg[x] >= deg[x + 1])

added = set()
def add_cycle(ci):
    cyc = HC[ci]
    xs = [m.NewBoolVar(f'x{ci}_{i}') for i in range(n)]
    ws = []
    for t in types:
        es = [i for i, e in enumerate(cyc) if (t & e) == e]
        if not es: continue
        y = m.NewBoolVar('')
        for i in es: m.AddImplication(xs[i], y)
        w = m.NewIntVar(0, n, '')
        m.Add(w == mult[t]).OnlyEnforceIf(y)
        ws.append(w)
    m.Add(sum(ws) <= sum(xs) - 1)
    added.add(ci)

t0 = time.time(); it = 0
log = open(args.out, 'w') if args.out else sys.stdout
while True:
    it += 1
    s = cp_model.CpSolver()
    s.parameters.num_workers = args.workers
    s.parameters.max_time_in_seconds = 3 * 3600
    st = s.Solve(m)
    if st == cp_model.INFEASIBLE:
        print(f'n={n} INFEASIBLE after {it} iterations, {len(added)} cycle constraints, {time.time()-t0:.1f}s', file=log, flush=True)
        break
    if st not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        print(f'n={n} status {s.StatusName(st)} it={it}', file=log, flush=True); break
    M = {t: s.Value(mult[t]) for t in types if s.Value(mult[t]) > 0}
    rb = [ci for ci in range(len(HC)) if ci not in added and rainbow(M, HC[ci]) is not None]
    bad = [ci for ci in added if rainbow(M, HC[ci]) is not None]
    assert not bad, 'encoding bug'
    if not rb:
        print(f'n={n} CANDIDATE COUNTEREXAMPLE it={it}', file=log, flush=True)
        js = [{'set': [x for x in range(n) if t >> x & 1], 'mult': k} for t, k in M.items()]
        print(json.dumps(js), file=log, flush=True)
        json.dump({'n': n, 'B': js}, open(f'cex_n{n}.json', 'w'))
        break
    # pick a spread-out batch
    step = max(1, len(rb) // args.batch)
    for ci in rb[::step][:args.batch]: add_cycle(ci)
    print(f'it={it} |B|={sum(M.values())} types={len(M)} rainbowcycles={len(rb)} added={len(added)} t={time.time()-t0:.1f}s solve={s.WallTime():.1f}s', file=log, flush=True)
