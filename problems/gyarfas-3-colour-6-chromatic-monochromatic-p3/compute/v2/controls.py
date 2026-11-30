"""Sanity controls for decomp2.decompose and for the 5-colourability filter (pysat, third method)."""
import itertools, sys, subprocess, networkx as nx
from decomp2 import decompose, parse_g6
def Kn(n): return n, list(itertools.combinations(range(n),2))
for n in range(3,8):
    r = decompose(*Kn(n)); print('K%d decomposable:'%n, r is not None)
# union of 3 edge-disjoint triangle factors on 9 vertices (affine plane AG(2,3) parallel classes)
pts=[(a,b) for a in range(3) for b in range(3)]; I={p:i for i,p in enumerate(pts)}
E=set()
for d in [(0,1),(1,0),(1,1)]:
    for p in pts:
        q=((p[0]+d[0])%3,(p[1]+d[1])%3); E.add(tuple(sorted((I[p],I[q]))))
print('3 parallel classes of AG(2,3), |E|=',len(E),'decomposable:', decompose(9, sorted(E)) is not None)
# C5 join K3 (chi 6, 8 vertices)
g=nx.complement(nx.disjoint_union(nx.complement(nx.cycle_graph(5)), nx.empty_graph(3)))
g=nx.disjoint_union(nx.cycle_graph(5), nx.complete_graph(3)); 
H=nx.Graph(g); H.add_edges_from((u,v) for u in range(5) for v in range(5,8))
print('C5 v K3: chi>=6 graph, decomposable:', decompose(8, [tuple(sorted(e)) for e in H.edges()]) is not None)
