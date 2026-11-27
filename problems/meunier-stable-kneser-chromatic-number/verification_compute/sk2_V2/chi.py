import sys, time
from ortools.sat.python import cp_model
from common import stable_sets

def graph(n,k,s):
    V=[frozenset(K) for K in stable_sets(n,k,s)]
    E=[(i,j) for i in range(len(V)) for j in range(i+1,len(V)) if not (V[i]&V[j])]
    return V,E

def colourable(n,k,s,c,timeout=1200):
    V,E=graph(n,k,s)
    # greedy clique for symmetry breaking
    adj=[set() for _ in V]
    for i,j in E: adj[i].add(j); adj[j].add(i)
    order=sorted(range(len(V)),key=lambda v:-len(adj[v])); cl=[]
    for v in order:
        if all(v in adj[u] for u in cl): cl.append(v)
    m=cp_model.CpModel()
    x=[[m.NewBoolVar("") for _ in range(c)] for _ in V]
    for v in range(len(V)): m.AddExactlyOne(x[v])
    for i,j in E:
        for a in range(c): m.AddBoolOr([x[i][a].Not(),x[j][a].Not()])
    for idx,v in enumerate(cl[:c]): m.Add(x[v][idx]==1)
    if len(cl)>c: return len(V),len(cl),"UNSAT(clique>c)"
    sol=cp_model.CpSolver(); sol.parameters.num_workers=3; sol.parameters.max_time_in_seconds=timeout
    st=sol.Solve(m)
    return len(V),len(cl),sol.StatusName(st)

def check_upper(n,k,s,c):
    """verify the explicit colouring min(min K, c) is proper (K labelled 1..n)"""
    V,E=graph(n,k,s)
    col=[min(min(K),c) for K in V]
    return all(col[i]!=col[j] for i,j in E)

if __name__=="__main__":
    for a in sys.argv[1:]:
        s,k=map(int,a.split(','))
        t=time.time()
        n=s*k+2
        r1=colourable(n,k,s,s+1)
        up=check_upper(n,k,s,s+2)
        # base case n=sk+1
        r0=colourable(n-1,k,s,s)
        up0=check_upper(n-1,k,s,s+1)
        print(dict(s=s,k=k,n=n,sk2_with_s_plus_1=r1,sk2_upper_ok=up,sk1_with_s=r0,sk1_upper_ok=up0,t=round(time.time()-t,1)),flush=True)
