import sys, itertools, networkx as nx
from pysat.solvers import Solver
from paired import edge_colourings, P3
# variant: allowed perms set; optional: fix bits on type-0 edges to 0
def solve(G,E,inc,tau,allowed,m0const=False):
    n=len(E); V=sorted(G)
    tv=lambda k:k+1
    pv={}; nxt=n+1
    for v in V:
        for s in range(6): pv[(v,s)]=nxt; nxt+=1
    cl=[]
    for v in V:
        cl.append([pv[(v,s)] for s in range(6) if P3[s] in allowed])
        for s in range(6):
            if P3[s] not in allowed: cl.append([-pv[(v,s)]])
            for r in range(s+1,6): cl.append([-pv[(v,s)],-pv[(v,r)]])
    if m0const:
        for k in range(n):
            if tau[k]==0: cl.append([-tv(k)])
    def f(v,j):
        for k in inc[v]:
            if tau[k]==j: return k
    for k,(u,v) in enumerate(E):
        i=tau[k]
        for su,sigma in enumerate(P3):
            for sv,rho in enumerate(P3):
                X={sigma[i],rho[i]}
                pre=[-pv[(u,su)],-pv[(v,sv)]]
                if i not in X: cl.append(pre); continue
                for j in range(3):
                    if j==i or j in X: continue
                    a,b=tv(f(u,j)),tv(f(v,j))
                    cl.append(pre+[a,b]); cl.append(pre+[-a,-b])
    with Solver(name='cd15',bootstrap_with=cl) as S:
        return S.solve()
variants0={
 'no3cyc':([p for p in P3 if any(p[i]==i for i in range(3))],False),
 'id+trans01_02':([(0,1,2),(1,0,2),(2,1,0)],False),
 'm0const':(P3,True),
 'trans_only':([p for p in P3 if sum(p[i]==i for i in range(3))==1],False),
}
variants={
 'id+3cyc':([(0,1,2),(1,2,0),(2,0,1)],False),
 'id+3cyc+':([(0,1,2),(1,2,0)],False),
}
if len(sys.argv)>2: variants={k:v for k,v in {**variants0,**variants}.items() if k in sys.argv[2:]}
fn=sys.argv[1]
for name,(allowed,mc) in variants.items():
    bad=0;tot=0;badg=set()
    for line in open(fn):
        G=nx.from_graph6_bytes(line.strip().encode())
        E,inc,cols=edge_colourings(G)
        for tau in cols:
            tot+=1
            if not solve(G,E,inc,tau,allowed,mc): bad+=1; badg.add(line.strip())
    print(fn,name,"taus",tot,"bad",bad,"graphs",len(badg))
