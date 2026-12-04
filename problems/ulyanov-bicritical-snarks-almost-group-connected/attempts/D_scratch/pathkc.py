"""Path-KC test: for pair x,y and a path P from x (avoiding y), is there a realization f of c(1_x+1_y)
such that the edges of P alternate between c and a single t != c (i.e. P inside H_d(f), d the third colour)?
Tests all shortest paths from x to every z (and from y), random pairs. Usage: pathkc.py file idx npairs"""
import sys, itertools, random, networkx as nx
from kc_lib import *
path=sys.argv[1]; idx=int(sys.argv[2]); npairs=int(sys.argv[3])
lines=[l.strip() for l in open(path,'rb') if l.strip()]
G=nx.convert_node_labels_to_integers(nx.from_graph6_bytes(lines[idx])); n=G.number_of_nodes()
pairs=list(itertools.combinations(range(n),2)); random.seed(2); random.shuffle(pairs)
tested=bad=0; badlist=[]
for x,y in pairs[:npairs]:
    reals=list(realizations(G,x,y))
    if not reals: continue
    for s in (x,y):
        o = y if s==x else x
        H=G.copy(); H.remove_node(o)
        for z in G:
            if z in (x,y): continue
            for P in nx.all_shortest_paths(H,s,z):
                es=[ekey(P[i],P[i+1]) for i in range(len(P)-1)]
                ok=False
                for f,c in reals:
                    cols={f[e] for e in es}
                    if len(cols - {c})<=1: ok=True;break
                tested+=1
                if not ok: bad+=1; badlist.append((x,y,P))
from collections import Counter; print("n",n,"tested",tested,"bad",bad,"bad lengths",Counter(len(p)-1 for _,_,p in badlist))
