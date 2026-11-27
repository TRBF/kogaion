import sys, itertools
from ortools.sat.python import cp_model
s,k=map(int,sys.argv[1:3]); n=s*k+2; L=n*k
W=[frozenset((t*s+(tau+t)//k)%n for t in range(k)) for tau in range(L)]
# check stability
for w in W:
    assert len(w)==k and all(min((a-b)%n,(b-a)%n)>=s for a,b in itertools.combinations(w,2))
# intersection offsets: is it circulant?
offs=[sorted((d) for d in range(L) if W[tau]&W[(tau+d)%L]) for tau in range(k)]
print("offsets from tau=0..k-1 equal?", all(o==offs[0] for o in offs)); print(offs[0][:60], len(offs[0]))
m=cp_model.CpModel(); x=[m.NewBoolVar("") for _ in range(L)]
for a in range(L):
    for b in range(a+1,L):
        if not W[a]&W[b]: m.AddBoolOr([x[a].Not(),x[b].Not()])
m.Add(x[0]==1); m.Maximize(sum(x)); sv=cp_model.CpSolver(); sv.parameters.num_workers=3
st=sv.Solve(m); print("max clique positions", sv.ObjectiveValue(), "k^2=",k*k)
