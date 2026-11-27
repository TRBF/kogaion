import sys, time
from math import comb
from ortools.sat.python import cp_model
from common import stable_sets

def solve_h(s,k,timeout=600):
    n=s*k+2
    V=stable_sets(n,k,s)
    sets=[frozenset(K) for K in V]
    N=len(V)
    m=cp_model.CpModel()
    x=[m.NewBoolVar(f"x{i}") for i in range(N)]
    for i in range(N):
        for j in range(i+1,N):
            if not (sets[i]&sets[j]):
                m.AddBoolOr([x[i].Not(),x[j].Not()])
    for p in range(1,n+1):
        m.AddBoolOr([x[i] for i in range(N) if p not in sets[i]])
    # symmetry break (rotation): WLOG some member avoids... skip; keep exact
    m.Maximize(sum(x))
    sol=cp_model.CpSolver(); sol.parameters.num_workers=3; sol.parameters.max_time_in_seconds=timeout
    t=time.time(); st=sol.Solve(m)
    star=max(sum(1 for S in sets if p in S) for p in range(1,n+1))
    return dict(s=s,k=k,n=n,V=N,expectedV=(s*k+2)*(k+1)//2,star=star,
                status=sol.StatusName(st),h=sol.ObjectiveValue() if st in (cp_model.OPTIMAL,cp_model.FEASIBLE) else None,
                bound=sol.BestObjectiveBound(),target=comb(k+1,2)-1,t=round(time.time()-t,1))

if __name__=="__main__":
    pairs=[tuple(map(int,a.split(','))) for a in sys.argv[1:]]
    for s,k in pairs:
        print(solve_h(s,k),flush=True)
