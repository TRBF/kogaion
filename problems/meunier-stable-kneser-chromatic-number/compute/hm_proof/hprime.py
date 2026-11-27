"""h'_s(sk+2,k): max intersecting family F in KG_s(sk+2,k) such that for every p, F contains a vertex K
with p not in K and p in a gap of K of length >= s+1 (i.e. F meets the embedded copy E_p of KG_s(sk+1,k)).
Also h (plain non-star). usage: hprime.py s k"""
import sys, itertools
from ortools.sat.python import cp_model
s,k=map(int,sys.argv[1:3]); n=s*k+2
V=[K for K in itertools.combinations(range(n),k) if all(min((a-b)%n,(b-a)%n)>=s for a,b in itertools.combinations(K,2))]
assert len(V)==n*(k+1)//2
def gaplen(K,p):
    L=sorted(K)
    for i in range(k):
        a=L[i]; b=L[(i+1)%k] if i<k-1 else L[0]+n
        if a<p<b or a<p+n<b: return b-a
    return 0
E=[[v for v,K in enumerate(V) if p not in K and gaplen(K,p)>=s+1] for p in range(n)]
assert all(len(e)==s*k+1 for e in E)
def solve(mode):
    m=cp_model.CpModel(); x=[m.NewBoolVar("") for _ in V]
    for a in range(len(V)):
        for b in range(a+1,len(V)):
            if not set(V[a])&set(V[b]): m.AddBoolOr([x[a].Not(),x[b].Not()])
    for p in range(n):
        if mode=='E': m.AddBoolOr([x[v] for v in E[p]])
        else: m.AddBoolOr([x[v] for v in range(len(V)) if p not in V[v]])
    m.AddBoolOr([x[v] for v in range(len(V)) if 0 in V[v]])
    m.Maximize(sum(x)); sv=cp_model.CpSolver(); sv.parameters.num_workers=3; sv.parameters.max_time_in_seconds=900
    st=sv.Solve(m); 
    if sv.StatusName(st)=="INFEASIBLE": return 0,"INF",[]
    return int(sv.ObjectiveValue()),sv.StatusName(st),[V[v] for v in range(len(V)) if sv.Value(x[v])]
h,st,F=solve('S'); hp,st2,F2=solve('E')
c=s+1; N=len(V)
print(f"s={s} k={k} |V|={N} h={h}({st}) h'={hp}({st2}) need<={(N-1)//c} star={k*(k+1)//2}", F2 if k<=4 else "",flush=True)
