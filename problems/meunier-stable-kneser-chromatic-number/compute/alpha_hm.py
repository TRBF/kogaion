"""For KG_s(n,k): alpha (max intersecting family), star size, Hilton-Milner number h
(max intersecting family not contained in a star), via CP-SAT (exact, status OPTIMAL required).
Also reports the counting test (chi-1)*h < |V| which, together with the star-removal lemma,
would give a pure counting proof of chi >= n-sk+s given the (n-1) case.
usage: alpha_hm.py s k n1 n2 [threads]"""
import sys, time
from ortools.sat.python import cp_model
from kg import build

def solve(V, masks, E, n, nonstar, threads):
    m = cp_model.CpModel()
    x = [m.NewBoolVar(f"x{i}") for i in range(len(V))]
    for a, b in E: m.AddBoolOr([x[a].Not(), x[b].Not()])
    if nonstar:
        for i in range(n):
            m.AddBoolOr([x[v] for v in range(len(V)) if not masks[v] >> i & 1])
    m.Maximize(sum(x))
    sv = cp_model.CpSolver(); sv.parameters.num_workers = threads; sv.parameters.max_time_in_seconds = 1800
    st = sv.Solve(m)
    if sv.StatusName(st) == "INFEASIBLE": return "INFEASIBLE", 0, 0, []
    fam = [sorted(V[i]) for i in range(len(V)) if sv.Value(x[i])]
    return sv.StatusName(st), int(sv.ObjectiveValue()), int(sv.BestObjectiveBound()), fam

s, k, n1, n2 = map(int, sys.argv[1:5]); th = int(sys.argv[5]) if len(sys.argv) > 5 else 2
for n in range(n1, n2 + 1):
    t0 = time.time()
    V, masks, E, adj = build(n, k, s, check=False)
    star = sum(1 for v in masks if v & 1)
    sa, a, ab, _ = solve(V, masks, E, n, False, th)
    sh, h, hb, fam = solve(V, masks, E, n, True, th)
    c = n - s * k + s - 1
    # verify HM family independently
    assert all(set(A) & set(B) for A in fam for B in fam) and (sh == 'INFEASIBLE' or all(any(i not in A for A in fam) for i in range(n)))
    print(f"s={s} k={k} n={n} |V|={len(V)} star={star} alpha={a}({sa},ub {ab}) HM={h}({sh},ub {hb}) "
          f"c=chi-1={c} |V|/alpha={len(V)/a:.3f} n/k={n/k:.3f} counting(c*HM<|V|)={c*hb < len(V)} t={time.time()-t0:.1f}s  HMfam={fam}", flush=True)
