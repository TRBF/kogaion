"""Generic SAT encoder for low-sensitivity 2-colourings of quotients / windows of Z^d.

A 'model' supplies:
  verts      : list of hashable keys (free colour variables)
  nbr(v,i,sg): key of neighbour v+sg*e_i, or ('FIX',col) for a fixed colour, or None (outside window, ignored)
  fixed      : dict key->colour (0 red, 1 blue) for forced free vertices
  constrained: iterable of keys at which sensitivity bound is imposed
Sensitivity bound: mode 's' -> #differing neighbours <= S ; mode 'r' -> #axes with a differing neighbour <= S.
Optionally separate bounds for red (SR) and blue (SB) points (axis/neighbour counts).
Colour var true = BLUE.
"""
from pysat.formula import IDPool, CNF
from pysat.card import CardEnc, EncType
from pysat.solvers import Solver


def encode(verts, nbr, d, fixed, constrained, S=None, mode='s', SR=None, SB=None, extra=None):
    pool = IDPool()
    cnf = CNF()
    col = {v: pool.id(('c', v)) for v in verts}
    TRUE = pool.id('TRUE')
    cnf.append([TRUE])

    def lit_of(key):
        if isinstance(key, tuple) and len(key) == 2 and key[0] == 'FIX':
            return TRUE if key[1] == 1 else -TRUE
        return col[key]

    for v, c in fixed.items():
        cnf.append([col[v] if c == 1 else -col[v]])
    if SR is None:
        SR = S
    if SB is None:
        SB = S
    for v in constrained:
        x = col[v]
        # 'blue-nb' literals and 'red-nb' literals per axis
        per_axis = []
        for i in range(d):
            lst = []
            for sg in (1, -1):
                k = nbr(v, i, sg)
                if k is None:
                    continue
                lst.append(lit_of(k))
            per_axis.append(lst)
        for (colour, bound) in ((0, SR), (1, SB)):
            if bound is None:
                continue
            # indicators: neighbour differs from v given v has colour `colour`
            inds = []
            for ai, lst in enumerate(per_axis):
                difl = [(l if colour == 0 else -l) for l in lst]  # true when neighbour has other colour
                if mode == 's':
                    inds.extend(difl)
                else:
                    difl = [l for l in difl if l != -TRUE]
                    if len(difl) == 0:
                        continue
                    if TRUE in difl:
                        inds.append(TRUE)
                    elif len(difl) == 1:
                        inds.append(difl[0])
                    else:
                        a = pool.id(('ax', v, ai, colour))
                        for l in difl:
                            cnf.append([-l, a])
                        inds.append(a)
            # condition: if colour(v)==colour then atmost(inds,bound)
            guard = x if colour == 0 else -x  # clause literal false when v has `colour`
            # fold constant literals
            inds2 = []
            nconst = 0
            for l in inds:
                if l == TRUE:
                    nconst += 1
                elif l == -TRUE:
                    pass
                else:
                    inds2.append(l)
            b = bound - nconst
            if b < 0:
                cnf.append([guard])
                continue
            if len(inds2) <= b:
                continue
            enc = CardEnc.atmost(lits=inds2, bound=b, vpool=pool, encoding=EncType.seqcounter)
            for cl in enc.clauses:
                cnf.append(cl + [guard])
    if extra:
        for cl in extra(col, pool):
            cnf.append(cl)
    return cnf, col, pool


def solve(cnf, col, name='cadical153', assumptions=(), timeout=None):
    with Solver(name=name, bootstrap_with=cnf.clauses) as s:
        ok = s.solve(assumptions=list(assumptions))
        if not ok:
            return None
        m = set(l for l in s.get_model() if l > 0)
        return {v: (1 if col[v] in m else 0) for v in col}
