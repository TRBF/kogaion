"""[bnb3 = bnb2 with LP points instead of ILP points at nodes; branching cycle = alive (no forced violator on the
path) Ham cycle, preferring ones rainbow in ceil(x); ILP only when all cycles are dead.]
Exhaustive branch-and-bound over Hall violators, with root symmetry breaking by the
minimum violator, for Salia's double-Hall conjecture at |A| = n.   (See report.md for proofs.)

Model: mult_t in {0..n} for every type t (subset of [n], |t|>=2).
  dHp rows:   sum_{t:|t&S|>=2} mult_t >= |S|   for all S, |S|>=2.
  For a set F of edges of K_n, T(F)={t : t contains an edge of F};  F is a *violator* iff
  sum_{T(F)} mult_t <= |F|-1.  A Ham cycle C is rainbow (<=> G has a 2n-cycle using that cyclic order)
  iff no F <= E(C) is a violator (Hall).  Proper subsets of E(C) are linear forests.
Order on linear forests/Ham cycles: key = (|F|, shape), shape = sorted path-length tuple ('C' for Ham cycle).
Root: a counterexample has a violator; let F* be one of minimum key; relabel A so that F* = rep(shape).
  Root child sigma: rep(sigma) is a violator, every forest with key < key(sigma) is a non-violator
  (these family rows are separated lazily).
Node: ILP point x (min sum mult, family cuts separated).  None -> prune.  No rainbow Ham cycle -> COUNTEREXAMPLE.
  Else pick a rainbow Ham cycle C of x; candidates F <= E(C) with key >= key(sigma), sorted by key;
  child i: F_i violator, F_1..F_{i-1} non-violators (disjoint, complete); LP-infeasible children pruned.
Usage: python bnb2.py n [--procs P] [--only SHAPEIDX] [--sample K]
"""
import sys, os, time, itertools, json, argparse, random
import numpy as np
import highspy

ap = argparse.ArgumentParser()
ap.add_argument('n', type=int)
ap.add_argument('--procs', type=int, default=1)
ap.add_argument('--only', type=int, default=None)
ap.add_argument('--sample', type=int, default=6)
ap.add_argument('--seed', type=int, default=1)
ap.add_argument('--skipsize', type=int, default=-1, help='TEST ONLY: drop dHp rows with |S|==k')
ap.add_argument('--tag', default='')
args = ap.parse_args()
n = args.n
pc = lambda x: bin(x).count('1')
types = [t for t in range(1 << n) if pc(t) >= 2]; NT = len(types)
E = [(u, v) for u in range(n) for v in range(u + 1, n)]; eid = {e: i for i, e in enumerate(E)}
emask = [(1 << u) | (1 << v) for u, v in E]
Cov = np.array([[(t & em) == em for t in types] for em in emask], dtype=bool)   # |E| x NT

# all linear forests (|F|>=3) and Ham cycles, as bitmasks over E
HCs = []; forests = set()
for p in itertools.permutations(range(1, n)):
    if p[0] > p[-1]: continue
    c = (0,) + p
    ce = [eid[tuple(sorted((c[i], c[(i + 1) % n])))] for i in range(n)]
    HCs.append(ce)
    for k in range(3, n):
        for F in itertools.combinations(ce, k): forests.add(sum(1 << i for i in F))
def shape(fm):
    es = [E[i] for i in range(len(E)) if fm >> i & 1]
    if len(es) == n: return ('C',)
    adj = {}
    for u, v in es: adj.setdefault(u, []).append(v); adj.setdefault(v, []).append(u)
    seen = set(); lens = []
    for s in adj:
        if s in seen: continue
        stack = [s]; seen.add(s); cnt = 0
        while stack:
            x = stack.pop(); cnt += 1
            for y in adj[x]:
                if y not in seen: seen.add(y); stack.append(y)
        lens.append(cnt - 1)
    return tuple(sorted(lens))
allF = sorted(forests) + [sum(1 << i for i in ce) for ce in HCs]
shapes_of = {}
for fm in allF: shapes_of.setdefault((pc(fm), shape(fm)), []).append(fm)
def skey(k): return (k[0], tuple(str(z) for z in k[1]))
SH = sorted(shapes_of, key=skey)      # shape order
shidx = {s: i for i, s in enumerate(SH)}
Fkey = {fm: shidx[(pc(fm), shape(fm))] for fm in allF}
Farr = np.array(allF, dtype=object)
Fkeyarr = np.array([Fkey[fm] for fm in allF])
Fsize = np.array([pc(fm) for fm in allF])

def TFvec(fm):
    v = np.zeros(NT, dtype=bool)
    for i in range(len(E)):
        if fm >> i & 1: v |= Cov[i]
    return v

dhp_rows = [(np.nonzero([pc(t & S) >= 2 for t in types])[0], pc(S)) for S in range(1 << n)
            if pc(S) >= 2 and pc(S) != args.skipsize]

class LP:
    def __init__(self):
        h = highspy.Highs(); h.setOptionValue('output_flag', False)
        h.setOptionValue('threads', 1); h.setOptionValue('presolve', 'off'); h.setOptionValue('solver', 'simplex')
        self.h = h
        for _ in range(NT): h.addVar(0, n)
        h.changeColsCost(NT, np.arange(NT, dtype=np.int32), np.ones(NT))
        for idx, k in dhp_rows:
            h.addRow(k, highspy.kHighsInf, len(idx), idx.astype(np.int32), np.ones(len(idx)))
        self.base = h.getNumRow()
    def nrow(self): return self.h.getNumRow()
    def add(self, fm, kind):
        idx = np.nonzero(TFvec(fm))[0].astype(np.int32); k = pc(fm)
        if kind == 'V': self.h.addRow(-highspy.kHighsInf, k - 1, len(idx), idx, np.ones(len(idx)))
        else: self.h.addRow(k, highspy.kHighsInf, len(idx), idx, np.ones(len(idx)))
    def truncate(self, r):
        m = self.nrow()
        if m > r: self.h.deleteRows(m - r, np.arange(r, m, dtype=np.int32))
    def feasible(self):
        self.h.run()
        return self.h.getModelStatus() == highspy.HighsModelStatus.kOptimal
    def ilp(self):
        self.h.changeColsIntegrality(NT, np.arange(NT, dtype=np.int32), np.array([highspy.HighsVarType.kInteger] * NT))
        self.h.run()
        st = self.h.getModelStatus()
        self.h.changeColsIntegrality(NT, np.arange(NT, dtype=np.int32), np.array([highspy.HighsVarType.kContinuous] * NT))
        if st != highspy.HighsModelStatus.kOptimal: return None
        return np.round(np.array(self.h.getSolution().col_value)).astype(int)

def rainbow(M, ce):
    cyc = [emask[i] for i in ce]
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

def run_root(si):
    random.seed(args.seed + si)
    t0 = time.time()
    sig = SH[si]; rep = shapes_of[sig][0]
    fam_mask = Fkeyarr < si
    famF = Farr[fam_mask]; famsize = Fsize[fam_mask]
    famTF = np.zeros((len(famF), NT), dtype=bool)
    for i in range(len(E)):
        bit = np.array([(int(f) >> i) & 1 for f in famF], dtype=bool) if len(famF) else np.zeros(0, bool)
        famTF |= bit[:, None] & Cov[i][None, :]
    lp = LP()
    lp.add(rep, 'V')
    stats = {'nodes': 0, 'lp': 0, 'ilp': 0, 'cuts': 0, 'maxdepth': 0}
    def separate(x, maxc=200):
        if len(famF) == 0: return 0
        xf = x.astype(np.float32)
        s = np.concatenate([famTF[i:i + 20000].astype(np.float32) @ xf for i in range(0, len(famF), 20000)])
        viol = np.nonzero(s < famsize - 1e-6)[0]
        if len(viol) > maxc: viol = viol[np.argsort(s[viol] - famsize[viol])[:maxc]]
        for j in viol: lp.add(int(famF[j]), 'N')
        stats['cuts'] += len(viol)
        return len(viol)
    def lp_point():
        # LP solve with lazy family-cut separation; returns x (float) or None
        while True:
            stats['lp'] += 1
            if not lp.feasible(): return None
            x = np.array(lp.h.getSolution().col_value)
            if separate(x) == 0: return x
    def node(depth, viols):
        stats['nodes'] += 1; stats['maxdepth'] = max(stats['maxdepth'], depth)
        x = lp_point()
        if x is None: return None
        def alive(ce):
            cm = sum(1 << i for i in ce)
            return not any((v & cm) == v for v in viols)
        Mc = {types[i]: int(np.ceil(x[i] - 1e-6)) for i in range(NT) if x[i] > 1e-6}
        order = list(range(len(HCs))); random.shuffle(order)
        pool = []; nal = 0
        for ci in order:
            ce = HCs[ci]
            if not alive(ce): continue
            nal += 1
            if rainbow(Mc, ce): pool.append(ce)
            if len(pool) >= args.sample: break
        if nal == 0:
            # every Ham cycle is forced non-rainbow: any integer point here is a counterexample
            stats['ilp'] += 1
            while True:
                xi = lp.ilp()
                if xi is None: return None
                if separate(xi) == 0: break
            return {types[i]: int(xi[i]) for i in range(NT) if xi[i] > 0}
        if not pool:
            pool = [HCs[ci] for ci in order if alive(HCs[ci])][:args.sample]
        best = None
        for ce in pool:
            cands = []
            for k in range(3, n + 1):
                for F in itertools.combinations(ce, k):
                    fm = sum(1 << i for i in F)
                    if Fkey[fm] >= si: cands.append(fm)
            cands.sort(key=lambda f: Fkey[f])
            r0 = lp.nrow(); kids = []
            for fm in cands:
                lp.add(fm, 'V'); stats['lp'] += 1
                ok = lp.feasible()
                lp.truncate(lp.nrow() - 1)
                if ok: kids.append(fm)
                lp.add(fm, 'N')
                if best is not None and len(kids) >= len(best[1]): break
            lp.truncate(r0)
            if best is None or len(kids) < len(best[1]): best = (cands, kids)
            if not kids: break
        cands, kids = best
        if depth <= 1 or stats['nodes'] % 50 == 0:
            print(f'[{si}{sig}] node {stats["nodes"]} d={depth} rows={lp.nrow()} alive>={nal} kids={len(kids)} t={time.time()-t0:.0f}s', flush=True)
        kidset = set(kids); r0 = lp.nrow()
        for fm in cands:
            if fm in kidset:
                r1 = lp.nrow()
                lp.add(fm, 'V')
                res = node(depth + 1, viols + [fm])
                if res is not None: return res
                lp.truncate(r1)
            lp.add(fm, 'N')
        lp.truncate(r0)
        return None
    res = node(0, [rep])
    out = {'shape_index': si, 'shape': [sig[0], list(sig[1])], 'rep_edges': [E[i] for i in range(len(E)) if rep >> i & 1],
           'result': 'COUNTEREXAMPLE' if res else 'NONE', 'time': round(time.time() - t0, 1), **stats}
    if res:
        out['instance'] = [{'set': [x for x in range(n) if t >> x & 1], 'mult': k} for t, k in res.items()]
    return out

if __name__ == '__main__':
    print(f'n={n} types={NT} forests={len(forests)} hamcycles={len(HCs)} shapes={len(SH)}', flush=True)
    todo = [args.only] if args.only is not None else list(range(len(SH)))
    ck = f'bnb3_n{n}{args.tag}_done.jsonl'
    done = set()
    if os.path.exists(ck) and args.skipsize < 0:
        for line in open(ck): done.add(json.loads(line)['shape_index'])
    todo = [s for s in todo if s not in done]
    T0 = time.time()
    if args.procs > 1:
        import multiprocessing as mp
        it = mp.Pool(args.procs).imap_unordered(run_root, todo)
    else:
        it = map(run_root, todo)
    found = False
    for out in it:
        print('DONE', json.dumps(out), flush=True)
        if args.skipsize < 0:
            with open(ck, 'a') as f: f.write(json.dumps(out) + '\n')
        if out['result'] == 'COUNTEREXAMPLE':
            found = True
            json.dump({'n': n, 'B': out['instance']}, open(f'cex_bnb3_n{n}{args.tag}_shape{out["shape_index"]}.json', 'w'))
    print(f'n={n} ALL ROOT CHILDREN FINISHED: {"COUNTEREXAMPLE FOUND" if found else "no counterexample"}; wall {time.time()-T0:.1f}s', flush=True)
