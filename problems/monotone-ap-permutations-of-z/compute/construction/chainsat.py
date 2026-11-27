"""Multi-stage SAT: find a word over window [lo,hi] and stage labels 1..K such that for every i the
prefix consisting of stages <= i is binary-tail certified and contains targets[i]."""
import sys, time, functools
from pysat.solvers import Solver
from cert import check, v2

def chain(targets, lo, hi, Z=True, solver='cadical195', fixed_prefix=(), timeout=None):
    K = len(targets)
    win = list(range(lo, hi + 1))
    idx = {v: i for i, v in enumerate(win)}
    m = len(win)
    nv = [0]
    def new():
        nv[0] += 1; return nv[0]
    # stage vars: st[v][i] = "v has stage <= i" (ladder), i=1..K ; st[v][K] false means never
    st = {v: [None] + [new() for _ in range(K)] for v in win}
    lt = {}
    for i in range(m):
        for j in range(i + 1, m):
            lt[(i, j)] = new()
    cl = []
    for v in win:
        for i in range(1, K):
            cl.append([-st[v][i], st[v][i + 1]])
    for i in range(m):
        for j in range(i + 1, m):
            for k in range(j + 1, m):
                a, b, c = lt[(i, j)], lt[(j, k)], lt[(i, k)]
                cl.append([-a, -b, c]); cl.append([a, b, -c])
    def BEF(u, v):
        i, j = idx[u], idx[v]
        return lt[(i, j)] if i < j else -lt[(j, i)]
    # stage monotone in order: if u stage<=i and v not stage<=i then u before v
    for u in win:
        for v in win:
            if u == v: continue
            for i in range(1, K + 1):
                cl.append([-st[u][i], st[v][i], BEF(u, v)])
    TRUE, FALSE = 'T', 'F'
    def IN(v, i):
        return st[v][i] if v in idx else FALSE
    def add(lits):
        out = []
        for l in lits:
            if l == TRUE: return
            if l == FALSE: continue
            out.append(l)
        cl.append(out)
    neg = lambda l: TRUE if l == FALSE else (FALSE if l == TRUE else -l)
    prefv = {}
    def PREF(i, node, bit):
        key = (i, node)
        if key not in prefv: prefv[key] = new()
        return prefv[key] if bit else -prefv[key]
    for a in win:
        for b in win:
            if a == b: continue
            r = b - a; c = b + r; d = c + r
            for i in range(1, K + 1):
                base = [neg(IN(a, i)), neg(IN(b, i)), neg(BEF(a, b))]
                if c in idx:
                    b1 = base + [neg(IN(c, i)), neg(BEF(b, c))]
                    if d in idx:
                        add(b1 + [IN(d, i)]); add(b1 + [BEF(d, c)])
                    else:
                        add(b1)
                k = v2(r); node = (k, a % (1 << k)); bit = (b >> k) & 1
                add(base + [IN(c, i), IN(d, i), PREF(i, node, bit)])
    for i, T in enumerate(targets, start=1):
        for t in T: add([IN(t, i)])
    for p, q in zip(fixed_prefix, fixed_prefix[1:]):
        add([BEF(p, q)])
    for p in fixed_prefix:
        add([IN(p, 1)])
        for v in win:
            if v not in fixed_prefix: add([BEF(p, v)])
    s = Solver(name=solver, bootstrap_with=cl)
    ok = s.solve()
    if not ok: return None
    model = set(l for l in s.get_model() if l > 0)
    val = lambda l: (l in model) if l > 0 else (-l not in model)
    stages = []
    W = [v for v in win if val(st[v][K])]
    W.sort(key=functools.cmp_to_key(lambda u, v: -1 if val(BEF(u, v)) else 1))
    res = []
    for i in range(1, K + 1):
        res.append([v for v in W if val(st[v][i])])
    return res

if __name__ == "__main__":
    n = int(sys.argv[1]); W = int(sys.argv[2])
    targets = [list(range(-i, i + 1)) for i in range(1, n + 1)]
    t0 = time.time()
    r = chain(targets, -W, W)
    if r is None: print("UNSAT", n, W, round(time.time() - t0, 1))
    else:
        for p in r: print(len(p), p, check(p)[:2])
        print(round(time.time() - t0, 1))
