"""Verifier: h_s(n,k) = max intersecting family of s-stable k-sets of Z_n not contained in a star, via CP-SAT (exact optimum)
and checks the counting inequality c*h < |V|, c = n-sk+s-1."""
import sys, time
from ortools.sat.python import cp_model
from vkg import verts
s, k = int(sys.argv[1]), int(sys.argv[2]); ns = list(range(int(sys.argv[3]), int(sys.argv[4]) + 1)); TL = float(sys.argv[5]) if len(sys.argv) > 5 else 3000
for n in ns:
    V = verts(n, k, s); N = len(V); c = n - s*k + s - 1
    m = cp_model.CpModel(); x = [m.NewBoolVar(f"x{i}") for i in range(N)]
    for a in range(N):
        for b in range(a+1, N):
            if not (V[a] & V[b]): m.AddBoolOr([x[a].Not(), x[b].Not()])
    for i in range(n): m.AddBoolOr([x[a] for a in range(N) if i not in V[a]])
    m.Maximize(sum(x))
    sol = cp_model.CpSolver(); sol.parameters.num_workers = 4; sol.parameters.max_time_in_seconds = TL
    t = time.time(); st = sol.Solve(m)
    if st == cp_model.INFEASIBLE: h = 0; status = "OPTIMAL(no nonstar family)"
    else:
        h = int(sol.ObjectiveValue()); ub = int(sol.BestObjectiveBound()); status = sol.StatusName(st)
        if st != cp_model.OPTIMAL: h = ub
        F = [V[a] for a in range(N) if sol.Value(x[a])]
        assert all(A & B for A in F for B in F) and all(any(i not in A for A in F) for i in range(n))
    print(f"s={s} k={k} n={n} N={N} c={c} h={h} status={status} c*h={c*h} counting={'OK' if c*h < N else 'FAILS'} t={time.time()-t:.1f}s", flush=True)
