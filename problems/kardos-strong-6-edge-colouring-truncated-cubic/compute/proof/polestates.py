"""Brute-force boundary state set of a 2-pole D (graph with exactly two degree-2 vertices u,v):
augmented truncation, SAT per state.  State = (a,A,b,B)."""
import itertools, networkx as nx
from pysat.solvers import Solver
from kempe import build, confl
from rung import ALL, rung, closure_type
def states(D,u,v):
    edges=[tuple(e) for e in D.edges()]
    # add pendant half-edges as edges to new leaf vertices 'Lu','Lv' (not truncated)
    inc={}
    for k,(x,y) in enumerate(edges):
        inc.setdefault(x,[]).append(k); inc.setdefault(y,[]).append(k)
    ku=len(edges); kv=ku+1
    inc[u].append(ku); inc[v].append(kv)
    vid={}
    for w in inc:
        for k in inc[w]: vid[(w,k)]=len(vid)
    TE=[];tag=[]
    for w in inc:
        a,b,c=inc[w]
        for x,y,o in ((a,b,c),(a,c,b),(b,c,a)):
            TE.append((vid[(w,x)],vid[(w,y)])); tag.append(('int',w,o))
    for k,(x,y) in enumerate(edges):
        TE.append((vid[(x,k)],vid[(y,k)])); tag.append(('ext',k))
    Lu=len(vid); Lv=Lu+1
    TE.append((vid[(u,ku)],Lu)); TE.append((vid[(v,kv)],Lv))
    C=confl(TE,Lv+1)
    m=len(TE); var=lambda e,c:6*e+c+1
    cl=[]
    for e in range(m):
        cl.append([var(e,c) for c in range(6)])
        for c in range(6):
            for d in range(c+1,6): cl.append([-var(e,c),-var(e,d)])
        for f in C[e]:
            if f>e:
                for c in range(6): cl.append([-var(e,c),-var(f,c)])
    gu,gv=m-2,m-1
    # exposed edges: internal edges of triangle at u touching port (u,ku)
    pu=vid[(u,ku)]; pv=vid[(v,kv)]
    Eu=[i for i,(x,y) in enumerate(TE[:m-2]) if tag[i][0]=='int' and pu in (x,y)]
    Ev=[i for i,(x,y) in enumerate(TE[:m-2]) if tag[i][0]=='int' and pv in (x,y)]
    S=Solver(name='cd15',bootstrap_with=cl)
    out=set()
    for (a,A,b,B) in ALL:
        # A colours on Eu edges (2 orders), similarly B; encode via clause-free assumption: try both orders
        found=False
        A_=sorted(A);B_=sorted(B)
        for oa in (A_,A_[::-1]):
            for ob in (B_,B_[::-1]):
                ass=[var(gu,a),var(gv,b),var(Eu[0],oa[0]),var(Eu[1],oa[1]),var(Ev[0],ob[0]),var(Ev[1],ob[1])]
                if S.solve(assumptions=ass): found=True;break
            if found: break
        if found: out.add((a,A,b,B))
    S.delete()
    return out
def diamond():
    D=nx.Graph([(0,1),(0,2),(1,2),(1,3),(2,3)])  # degree-2: 0,3
    return D,0,3
def add_rung(D,u,v):
    D=D.copy(); nu,nv=('r',len(D)),('r',len(D)+1)
    D.add_edges_from([(nu,u),(nv,v),(nu,nv)])
    return D,nu,nv
if __name__=="__main__":
    D,u,v=diamond()
    S0=states(D,u,v); print("diamond",len(S0))
    D1,u1,v1=add_rung(D,u,v)
    S1=states(D1,u1,v1); print("rung+diamond",len(S1), "rung(S0)==S1:", rung(S0)==S1)
    D2,u2,v2=add_rung(D1,u1,v1)
    S2=states(D2,u2,v2); print("2rung+diamond",len(S2), "rung(S1)==S2:", rung(S1)==S2)
    C=closure_type(); print("C<=S0",C<=S0,"C<=S1",C<=S1)
