import itertools, sys
from latsat import encode, solve


def torus_model(d, N):
    """Periodic colourings: Z^d / N Z^d. Returns verts, nbr."""
    verts = list(itertools.product(range(N), repeat=d))

    def nbr(v, i, sg):
        w = list(v)
        w[i] = (w[i] + sg) % N
        return tuple(w)
    return verts, nbr


def nontriv_extra(d, N, origin=None):
    origin = origin or tuple([0] * d)

    def extra(col, pool):
        cls = []
        for i in range(d):
            cl = []
            for t in range(1, N):
                w = list(origin)
                w[i] = (w[i] + t) % N
                cl.append(col[tuple(w)])
            cls.append(cl)
        return cls
    return extra


def sens(colour, verts, nbr, d, v):
    c = colour[v]
    s = 0
    r = 0
    for i in range(d):
        hit = 0
        for sg in (1, -1):
            k = nbr(v, i, sg)
            if k is None:
                continue
            kc = k[1] if (isinstance(k, tuple) and len(k) == 2 and k[0] == 'FIX') else colour[k]
            if kc != c:
                s += 1
                hit = 1
        r += hit
    return s, r


def check(colour, verts, nbr, d, constrained):
    S = R = 0
    for v in constrained:
        s, r = sens(colour, verts, nbr, d, v)
        S = max(S, s)
        R = max(R, r)
    return S, R


def torus_search(d, N, S, mode, SR=None, SB=None):
    verts, nbr = torus_model(d, N)
    fixed = {tuple([0] * d): 0}
    cnf, col, pool = encode(verts, nbr, d, fixed, verts, S=S, mode=mode, SR=SR, SB=SB,
                            extra=nontriv_extra(d, N))
    sol = solve(cnf, col)
    if sol is None:
        return None
    return sol, check(sol, verts, nbr, d, verts)


if __name__ == '__main__':
    d, N, S, mode = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    res = torus_search(d, N, S, mode)
    if res is None:
        print('UNSAT', d, N, S, mode)
    else:
        sol, (s, r) = res
        print('SAT', d, N, S, mode, 'verified s=', s, 'r=', r, 'blue frac', sum(sol.values()) / len(sol))
