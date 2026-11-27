"""SAT search for certified extensions: given certified word P and targets T, find a word X with
values in a window such that P+X is certified (cert.check) and contains T."""
import itertools, sys, time
from pysat.solvers import Solver
from pysat.card import CardEnc, EncType
from cert import check, v2

TRUE, FALSE = 'T', 'F'

def ext(P, T, lo, hi, maxadd=None, Z=True, solver='cadical195', extra=None):
    Pset = {v: i for i, v in enumerate(P)}
    win = [v for v in range(lo, hi + 1) if v not in Pset]
    idx = {v: i for i, v in enumerate(win)}
    nv = [0]
    def new():
        nv[0] += 1; return nv[0]
    inv = {v: new() for v in win}
    m = len(win)
    lt = {}
    for i in range(m):
        for j in range(i + 1, m):
            lt[(i, j)] = new()
    def IN(v):
        if v in Pset: return TRUE
        if v in inv: return inv[v]
        return FALSE
    def BEF(u, v):
        pu, pv = u in Pset, v in Pset
        if pu and pv: return TRUE if Pset[u] < Pset[v] else FALSE
        if pu: return TRUE
        if pv: return FALSE
        i, j = idx[u], idx[v]
        return lt[(i, j)] if i < j else -lt[(j, i)]
    prefv = {}
    def PREF(node, bit):
        if node not in prefv: prefv[node] = new()
        return prefv[node] if bit else -prefv[node]
    def neg(l):
        return FALSE if l == TRUE else TRUE if l == FALSE else -l
    clauses = []
    def add(lits):
        out = []
        for l in lits:
            if l == TRUE: return
            if l == FALSE: continue
            out.append(l)
        clauses.append(out)
    # transitivity
    for i in range(m):
        for j in range(i + 1, m):
            for k in range(j + 1, m):
                a, b, c = lt[(i, j)], lt[(j, k)], lt[(i, k)]
                clauses.append([-a, -b, c]); clauses.append([a, b, -c])
    allv = list(Pset) + win
    vals = set(allv)
    for a in allv:
        for b in allv:
            if a == b: continue
            r = b - a; c = b + r; d = c + r
            if not Z and (c < 0 or d < 0):
                # in N, the missing continuation never exists
                if c in vals and c >= 0:
                    pass
                else:
                    continue
            base = [neg(IN(a)), neg(IN(b)), neg(BEF(a, b))]
            if c in vals:
                # C1 for triple a,b,c
                b1 = base + [neg(IN(c)), neg(BEF(b, c))]
                if not Z and d < 0:
                    pass
                elif d in vals:
                    add(b1 + [IN(d)]); add(b1 + [BEF(d, c)])
                else:
                    add(b1)
            # C2 for pair a,b
            if not Z and (c < 0 or d < 0): continue
            k = v2(r); node = (k, a % (1 << k)); bit = (b >> k) & 1
            add(base + [IN(c), IN(d), PREF(node, bit)])
    for t in T:
        add([IN(t)])
    if extra:
        for cl in extra(IN, BEF): add(cl)
    s = Solver(name=solver, bootstrap_with=clauses)
    if maxadd is not None:
        card = CardEnc.atmost(lits=[inv[v] for v in win], bound=maxadd, top_id=nv[0], encoding=EncType.seqcounter)
        for cl in card.clauses: s.add_clause(cl)
    ok = s.solve()
    if not ok:
        s.delete(); return None
    model = set(l for l in s.get_model() if l > 0)
    s.delete()
    X = [v for v in win if inv[v] in model]
    import functools
    def cmpf(u, v):
        return -1 if BEF(u, v) in model or (BEF(u, v) == TRUE) else 1
    def bef_val(u, v):
        l = BEF(u, v)
        if l == TRUE: return True
        if l == FALSE: return False
        return (l > 0 and l in model) or (l < 0 and -l not in model)
    X.sort(key=functools.cmp_to_key(lambda u, v: -1 if bef_val(u, v) else 1))
    return X
