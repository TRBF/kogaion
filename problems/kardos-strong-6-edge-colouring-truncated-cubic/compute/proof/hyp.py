"""Test structural restrictions of the paired scheme (x: bits, pi: perms)."""
import sys, itertools, networkx as nx
from pysat.solvers import Solver
from paired import edge_colourings, P3
def solve(G,E,inc,tau,restr):
    n=len(E); V=sorted(G); tv=lambda k:k+1
    pv={}; nxt=n+1
    for v in V:
        for s in range(6): pv[(v,s)]=nxt; nxt+=1
    cl=[]
    allowed=restr.get('perms',P3)
    for v in V:
        cl.append([pv[(v,s)] for s in range(6) if P3[s] in allowed])
        for s in range(6):
            if P3[s] not in allowed: cl.append([-pv[(v,s)]])
            for r in range(s+1,6): cl.append([-pv[(v,s)],-pv[(v,r)]])
    def f(v,j):
        for k in inc[v]:
            if tau[k]==j: return k
    for k,(u,v) in enumerate(E):
        i=tau[k]
        for j in range(3):
            if j==i: continue
            a,b=tv(f(u,j)),tv(f(v,j))
            # eq_j(e): a==b.  restriction: if type i not in Fallowed types, forbid eq
            if i not in restr.get('Ftypes',(0,1,2)):
                cl.append([a,b]); cl.append([-a,-b])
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
R={'F_sub_M0':{'Ftypes':(0,)},'F_avoid_M0':{'Ftypes':(1,2)}}
fn=sys.argv[1]
for name in sys.argv[2:]:
    tot=bad=0; gs=0; gall=0
    for line in open(fn):
        G=nx.from_graph6_bytes(line.strip().encode())
        E,inc,cols=edge_colourings(G)
        if not cols: continue
        gall+=1; ok=False
        for tau in cols:
            tot+=1
            if solve(G,E,inc,tau,R[name]): ok=True
            else: bad+=1
        gs+=ok
    print(fn,name,"taus",tot,"bad",bad,"graphs",gall,"graphs with some good tau",gs)
