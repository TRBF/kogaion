# Feasibility: is there a NON-STAR intersecting family of size = star size C(k+1,2)? (Talbot uniqueness at n=sk+2)
import sys,time
from math import comb
from ortools.sat.python import cp_model
from common import stable_sets
for a in sys.argv[1:]:
    s,k=map(int,a.split(',')); n=s*k+2
    V=[frozenset(K) for K in stable_sets(n,k,s)]; N=len(V); t=time.time()
    m=cp_model.CpModel(); x=[m.NewBoolVar("") for _ in V]
    bits=[sum(1<<(p-1) for p in K) for K in V]
    for i in range(N):
        bi=bits[i]
        for j in range(i+1,N):
            if not bi&bits[j]: m.AddBoolOr([x[i].Not(),x[j].Not()])
    for p in range(1,n+1): m.AddBoolOr([x[i] for i in range(N) if p not in V[i]])
    m.Add(sum(x)>=comb(k+1,2))
    so=cp_model.CpSolver(); so.parameters.num_workers=3; so.parameters.max_time_in_seconds=1800
    st=so.Solve(m)
    print(dict(s=s,k=k,n=n,V=N,nonstar_of_star_size=so.StatusName(st),t=round(time.time()-t,1)),flush=True)
