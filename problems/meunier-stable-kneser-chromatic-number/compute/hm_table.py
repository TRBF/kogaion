"""Table of h_s(n,k) for n = sk+e (small e), via CP-SAT (exact). prints counting margin |V| - c*h.
usage: hm_table.py e smin smax kmin kmax"""
import sys
from ortools.sat.python import cp_model
from kg import build
e, s1, s2, k1, k2 = map(int, sys.argv[1:6])
def hm(V, masks, E, n):
    m = cp_model.CpModel(); x = [m.NewBoolVar("") for _ in V]
    for a, b in E: m.AddBoolOr([x[a].Not(), x[b].Not()])
    for i in range(n): m.AddBoolOr([x[v] for v in range(len(V)) if not masks[v] >> i & 1])
    m.AddBoolOr([x[v] for v in range(len(V)) if masks[v] & 1])  # rotation: WLOG some member contains 0
    m.Maximize(sum(x)); sv = cp_model.CpSolver(); sv.parameters.num_workers = 1; sv.parameters.max_time_in_seconds = 600
    st = sv.Solve(m)
    if sv.StatusName(st) == "INFEASIBLE": return 0, "INF"
    return int(sv.BestObjectiveBound()), sv.StatusName(st)
for s in range(s1, s2 + 1):
    for k in range(k1, k2 + 1):
        n = s * k + e
        V, masks, E, adj = build(n, k, s, check=False)
        h, st = hm(V, masks, E, n); c = n - s * k + s - 1
        print(f"s={s} k={k} n={n} |V|={len(V)} c={c} h<={h} ({st}) margin |V|-c*h = {len(V) - c*h}", flush=True)
