"""Hilton-Milner-type variants via CP-SAT.
mode 'ear' : maximize |F| over intersecting F NOT contained in any ear-star  (=> uniqueness of ear-stars if < C_{N-3})
mode 'diag': maximize |F| over intersecting F NOT contained in any diagonal-star (no common diagonal to all members)."""
import sys, time
from ortools.sat.python import cp_model
from cpsat import build
import tri
N = int(sys.argv[1]); mode = sys.argv[2]; tl = float(sys.argv[3]) if len(sys.argv) > 3 else 3000
workers = int(sys.argv[4]) if len(sys.argv) > 4 else 12
m, x, T = build(N, None)
D = tri.diagonals(N)
diags = tri.ears(N) if mode == "ear" else list(range(len(D)))
for d in diags:
    m.AddBoolOr([x[i] for i, t in enumerate(T) if not (t >> d & 1)])
s = cp_model.CpSolver(); s.parameters.num_workers = workers; s.parameters.max_time_in_seconds = tl
s.parameters.log_search_progress = True
t0 = time.time(); st = s.Solve(m)
print("RESULT N", N, "mode", mode, "STATUS", s.StatusName(st), "obj", s.ObjectiveValue(), "bound", s.BestObjectiveBound(), "time", round(time.time()-t0, 1))
if st in (cp_model.OPTIMAL, cp_model.FEASIBLE):
    F = [i for i in range(len(T)) if s.Value(x[i])]
    import json; json.dump({"N": N, "mode": mode, "status": s.StatusName(st), "family_masks": [T[i] for i in F],
        "family": [[D[b] for b in range(len(D)) if T[i] >> b & 1] for i in F]}, open(f"hm_{mode}_N{N}.json", "w"))
