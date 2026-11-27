"""Does there exist g:{0,1}^d->{0,1} with deg(g)<=D, g(0)=0, g(e_i)=1 for all i?
deg(g)<=D  <=>  c_T = sum_{U subset T} (-1)^{|T|-|U|} g(1_U) = 0 for all |T|>D.
"""
import itertools, sys
from ortools.sat.python import cp_model

def search(d, D, tl=600):
    m = cp_model.CpModel()
    g = [m.NewBoolVar('g%d' % y) for y in range(1 << d)]
    m.Add(g[0] == 0)
    for i in range(d):
        m.Add(g[1 << i] == 1)
    for T in range(1 << d):
        if bin(T).count('1') <= D:
            continue
        terms = []
        U = T
        while True:
            sign = -1 if (bin(T).count('1') - bin(U).count('1')) % 2 else 1
            terms.append(sign * g[U])
            if U == 0: break
            U = (U - 1) & T
        m.Add(sum(terms) == 0)
    s = cp_model.CpSolver()
    s.parameters.max_time_in_seconds = tl
    s.parameters.num_workers = 2
    st = s.Solve(m)
    name = s.StatusName(st)
    sol = None
    if st in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        sol = [s.Value(x) for x in g]
    return name, sol

if __name__ == '__main__':
    D = int(sys.argv[1])
    for d in map(int, sys.argv[2:]):
        name, sol = search(d, D)
        print('D=%d d=%d : %s' % (D, d, name), flush=True)
        if sol is not None:
            print('  ones:', [y for y in range(1 << d) if sol[y]][:80])
