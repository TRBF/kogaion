"""Exact SAT decision of rc(G)=2 for graph6 graphs (independent of rc2ls.c).
CNF: var x_e per edge (True=red). For each non-adjacent pair {u,v} and common
nbr w: aux y = x_uw XOR x_wv  encoded by (-y | x_uw | x_wv), (-y | -x_uw | -x_wv)
(only the direction y -> XOR is needed). Clause: OR_w y_{uvw}. Symmetry: fix
x_{e0}=True (colour swap). Model verified by a separate checker.
usage: python rc2sat.py infile.g6 [nproc]  -> prints stats, UNSAT graphs."""
import sys, time
from multiprocessing import Pool
import networkx as nx
from pysat.solvers import Cadical153

def build_cnf(G):
    nodes=sorted(G.nodes()); E={}
    for (a,b) in G.edges():
        E[frozenset((a,b))]=len(E)+1
    nv=len(E); cls=[]
    for i,u in enumerate(nodes):
        for v in nodes[i+1:]:
            if G.has_edge(u,v): continue
            big=[]
            for w in set(G[u])&set(G[v]):
                a=E[frozenset((u,w))]; b=E[frozenset((w,v))]
                nv+=1; y=nv
                cls.append([-y,a,b]); cls.append([-y,-a,-b]); big.append(y)
            cls.append(big)  # empty clause if diameter>2
    if E: cls.append([1])
    return E,nv,cls

def check(G,E,model):
    s=set(l for l in model if l>0)
    col={e:(i in s) for e,i in E.items()}
    for u in G:
        for v in G:
            if u<v and not G.has_edge(u,v):
                if not any(col[frozenset((u,w))]!=col[frozenset((w,v))] for w in G[u] if G.has_edge(w,v)):
                    return False
    return True

def work(line):
    G=nx.from_graph6_bytes(line.encode())
    n=G.number_of_nodes()
    if G.number_of_edges()==n*(n-1)//2: return ('complete',line,0.0)
    t=time.time()
    E,nv,cls=build_cnf(G)
    with Cadical153(bootstrap_with=cls) as S:
        r=S.solve(); m=S.get_model() if r else None
    dt=time.time()-t
    if r:
        if not check(G,E,m): return ('BUG',line,dt)
        return ('sat',line,dt)
    return ('UNSAT',line,dt)

if __name__=='__main__':
    lines=[l.strip() for l in open(sys.argv[1]) if l.strip()]
    npr=int(sys.argv[2]) if len(sys.argv)>2 else 6
    cnt={}; worst=[]
    with Pool(npr) as P:
        for st,l,dt in P.imap_unordered(work,lines,chunksize=200):
            cnt[st]=cnt.get(st,0)+1
            if st in('UNSAT','BUG'): print(st,l,flush=True)
            worst.append((dt,l)); worst=sorted(worst,reverse=True)[:5]
    print('file',sys.argv[1],'counts',cnt)
    print('slowest',worst)
