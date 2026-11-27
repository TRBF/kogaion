"""Finite relaxation of a nontrivial colouring C of Z^d with axis-sensitivity r(C) <= r.

For each axis i let k_i be the first blue point on the axis (WLOG k_i>0 after reflecting; take minimal |k|
on the side where a blue point exists ... we only use: C(0)=red, C(k_i e_i)=blue, C((k_i-1) e_i)=red when k_i>=2,
which holds if k_i is chosen as the blue axis point closest to 0 on its side).
Type A axis (k_i = 1): levels {0,1}, the step 0->1 is a lattice edge.
Type B axis (k_i >= 2): levels {0, k_i-1, k_i}, only the step k_i-1 -> k_i is a lattice edge.
F = C restricted to the product grid. Constraints:
 (1) F(0)=0, F(top_i)=1, F(mid_i)=0 (type B).
 (2) interaction order <= D=r^2: every mixed difference over consecutive level pairs in >D coordinates vanishes
     (each such box difference is a signed sum of unit-cube mixed differences of C, which vanish by Huang).
 (3) at every grid point, #axes whose lattice-edge neighbour in the grid differs <= r.
Infeasible for all a (= # type-A axes) => no nontrivial colouring with r(C) <= r in dimension d.
"""
import itertools, sys
from ortools.sat.python import cp_model

def build(d, a, r, D=None, tl=3600, workers=2):
    D = r * r if D is None else D
    nl = [2] * a + [3] * (d - a)
    pts = list(itertools.product(*[range(n) for n in nl]))
    m = cp_model.CpModel()
    F = {p: m.NewBoolVar(str(p)) for p in pts}
    z = tuple([0] * d)
    m.Add(F[z] == 0)
    for i in range(d):
        top = list(z); top[i] = nl[i] - 1
        m.Add(F[tuple(top)] == 1)
        if nl[i] == 3:
            mid = list(z); mid[i] = 1
            m.Add(F[tuple(mid)] == 0)
    # (2)
    nc = 0
    for t in range(D + 1, d + 1):
        for T in itertools.combinations(range(d), t):
            rest = [i for i in range(d) if i not in T]
            for lowT in itertools.product(*[range(nl[i] - 1) for i in T]):
                for restv in itertools.product(*[range(nl[i]) for i in rest]):
                    terms = []
                    for eps in itertools.product((0, 1), repeat=t):
                        p = [0] * d
                        for i, v in zip(rest, restv): p[i] = v
                        for i, lo, e in zip(T, lowT, eps): p[i] = lo + e
                        sgn = -1 if (t - sum(eps)) % 2 else 1
                        terms.append(sgn * F[tuple(p)])
                    m.Add(sum(terms) == 0); nc += 1
    # (3)
    for p in pts:
        difs = []
        for i in range(d):
            if nl[i] == 2:
                q = list(p); q[i] = 1 - p[i]
            else:
                if p[i] == 0: continue
                q = list(p); q[i] = 3 - p[i]  # 1<->2
            q = tuple(q)
            dv = m.NewBoolVar('')
            m.AddBoolXOr([F[p], F[q], dv.Not()])  # dv == F[p] xor F[q]
            difs.append(dv)
        if len(difs) > r:
            m.Add(sum(difs) <= r)
    s = cp_model.CpSolver()
    s.parameters.max_time_in_seconds = tl
    s.parameters.num_workers = workers
    st = s.Solve(m)
    return s.StatusName(st), nc

if __name__ == '__main__':
    d, r = int(sys.argv[1]), int(sys.argv[2])
    D = int(sys.argv[3]) if len(sys.argv) > 3 and sys.argv[3] != '-' else None
    alist = range(d + 1) if len(sys.argv) <= 4 else map(int, sys.argv[4].split(','))
    for a in alist:
        st, nc = build(d, a, r, D)
        print('d=%d r=%d D=%s a=%d : %s (%d order constraints)' % (d, r, D, a, st, nc), flush=True)
