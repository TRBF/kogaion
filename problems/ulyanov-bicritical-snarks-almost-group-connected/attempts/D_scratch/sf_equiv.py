"""Check Lemma SF-equiv: for x,y non-adjacent, m in N(x), N(x)={a,b,m}:
(exists realization f of c(1_x+1_y) with f(xm)=c)  <=>  (G-x-y)+ab (multigraph) is 3-edge-colourable.
Usage: sf_equiv.py file.g6 idx..."""
import sys, itertools, networkx as nx
from kc_lib import *
def colourable_multi(H):
    # H: nx.MultiGraph; brute-force backtracking on edges
    E=list(H.edges(keys=True)); used={v:0 for v in H}
    def rec(i):
        if i==len(E): return True
        u,v,_=E[i]
        for c in range(3):
            if (used[u]>>c)&1 or (used[v]>>c)&1: continue
            used[u]|=1<<c; used[v]|=1<<c
            if rec(i+1): return True
            used[u]&=~(1<<c); used[v]&=~(1<<c)
        return False
    E.sort(key=lambda e:(min(e[0],e[1])))
    return rec(0)
path=sys.argv[1]; lines=[l.strip() for l in open(path,'rb') if l.strip()]
for idx in map(int,sys.argv[2:]):
    G=nx.convert_node_labels_to_integers(nx.from_graph6_bytes(lines[idx])); n=G.number_of_nodes(); chk=0
    for x,y in itertools.permutations(range(n),2):
        if G.has_edge(x,y): continue
        reals=list(realizations(G,x,y))
        for m in G[x]:
            a,b=[u for u in G[x] if u!=m]
            lhs=any(f[ekey(x,m)]==c for f,c in reals)
            H=nx.MultiGraph(G.subgraph([v for v in G if v not in (x,y)])); H.add_edge(a,b)
            rhs=colourable_multi(H)
            assert lhs==rhs,(idx,x,y,m,lhs,rhs); chk+=1
    print(path.split('/')[-1],idx,'checked',chk,'OK')
