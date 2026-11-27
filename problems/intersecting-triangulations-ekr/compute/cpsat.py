"""Exact alpha(KG(T_N)) via OR-tools CP-SAT. Mode 'max': maximize |F|.
Mode 'feas K': decide whether an intersecting family of size >= K exists (proof of infeasibility = upper bound K-1)."""
import sys, time
from ortools.sat.python import cp_model
from common import setup
import cliquelp

def build(N, K=None, extra_cliques=True):
    D, T, vperms, orb, reps, nb = setup(N); n = len(T)
    m = cp_model.CpModel()
    x = [m.NewBoolVar(f"x{i}") for i in range(n)]
    for i in range(n):
        for j in range(i+1, n):
            if nb[i] >> j & 1: m.AddBoolOr([x[i].Not(), x[j].Not()])
    if extra_cliques:
        import cliques as C
        _, _, CL = C.ear_perfect_cliques(N) if N <= 10 else (None, None, [])
        for cl in CL:
            if len(cl) >= 3: m.AddAtMostOne([x[i] for i in cl])
    if K is None: m.Maximize(sum(x))
    else: m.Add(sum(x) >= K)
    return m, x, T

if __name__ == "__main__":
    N = int(sys.argv[1]); K = int(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[2] != "max" else None
    tl = float(sys.argv[3]) if len(sys.argv) > 3 else 3000
    m, x, T = build(N, K)
    s = cp_model.CpSolver()
    s.parameters.num_workers = 12; s.parameters.max_time_in_seconds = tl
    s.parameters.log_search_progress = True; s.parameters.symmetry_level = 4
    t0 = time.time(); st = s.Solve(m)
    print("STATUS", s.StatusName(st), "obj", s.ObjectiveValue() if K is None else None, "bound", s.BestObjectiveBound() if K is None else None, "time", time.time()-t0)
