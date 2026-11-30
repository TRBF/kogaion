"""V2 independent check: h_s(sk+2,k) (max non-star intersecting family) and chi(KG_s(sk+2,k)).
Built from scratch: vertices by brute force over combinations with the cyclic-distance test."""
import sys, itertools, math
from ortools.sat.python import cp_model

def verts(n,s,k):
    out=[]
    for K in itertools.combinations(range(n),k):
        ok=all(s<=abs(i-j)<=n-s for i,j in itertools.combinations(K,2))
        if ok: out.append(frozenset(K))
    return out

def h(n,s,k,V,timeout=600):
    m=cp_model.CpModel(); x=[m.NewBoolVar(f"x{i}") for i in range(len(V))]
    for i in range(len(V)):
        for j in range(i+1,len(V)):
            if not (V[i]&V[j]): m.AddBoolOr([x[i].Not(),x[j].Not()])
    for p in range(n):
        m.AddBoolOr([x[i] for i,A in enumerate(V) if p not in A])
    m.Maximize(sum(x))
    sol=cp_model.CpSolver(); sol.parameters.max_time_in_seconds=timeout; sol.parameters.num_workers=8
    st=sol.Solve(m)
    if st in (cp_model.OPTIMAL,): return int(sol.ObjectiveValue()),"OPT"
    if st==cp_model.FEASIBLE: return (int(sol.ObjectiveValue()),int(sol.BestObjectiveBound())),"FEAS"
    if st==cp_model.INFEASIBLE: return 0,"INFEAS(no nonstar family)"
    return None,sol.StatusName(st)

def colorable(V,c,timeout=600):
    m=cp_model.CpModel(); x=[[m.NewBoolVar("") for _ in range(c)] for _ in V]
    for i in range(len(V)): m.AddExactlyOne(x[i])
    for i in range(len(V)):
        for j in range(i+1,len(V)):
            if not (V[i]&V[j]):
                for a in range(c): m.AddBoolOr([x[i][a].Not(),x[j][a].Not()])
    m.Add(x[0][0]==1)
    sol=cp_model.CpSolver(); sol.parameters.max_time_in_seconds=timeout; sol.parameters.num_workers=8
    return sol.StatusName(sol.Solve(m))

for arg in sys.argv[1:]:
    s,k,mode=arg.split(","); s=int(s);k=int(k); n=s*k+2
    V=verts(n,s,k)
    star=[sum(1 for A in V if p in A) for p in range(n)]
    line=f"s={s} k={k} n={n} |V|={len(V)} expected|V|={(n*(k+1))//2} star={set(star)} C(k+1,2)={math.comb(k+1,2)} cond(2s>k^2-k-4)={2*s>k*k-k-4}"
    if 'h' in mode: line+=f" h={h(n,s,k,V)} predicted={math.comb(k+1,2)-1 if k>=3 else 0}"
    if 'c' in mode: line+=f" (s+1)-colorable:{colorable(V,s+1)} (s+2)-colorable:{colorable(V,s+2)}"
    print(line,flush=True)
