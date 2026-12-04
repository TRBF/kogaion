"""Singleton freedom SF: for colourable pair (x,y) and each edge e at x (e != xy), is there a realization f of
c(1_x+1_y) with f(e) = c (i.e. e is the singleton c-edge at x, or x has pattern (c,c,c))?
Usage: sf_test.py file.g6 [idx...]  (all graphs if no idx)"""
import sys, itertools, networkx as nx
from kc_lib import *
path=sys.argv[1]
lines=[l.strip() for l in open(path,'rb') if l.strip()]
idxs=list(map(int,sys.argv[2:])) or range(len(lines))
for idx in idxs:
    G=nx.convert_node_labels_to_integers(nx.from_graph6_bytes(lines[idx])); n=G.number_of_nodes()
    tot=bad=0; ex=[]
    for x,y in itertools.permutations(range(n),2):
        need={ekey(x,u) for u in G[x] if u!=y}; got=set(); any_=False
        for f,c in realizations(G,x,y):
            any_=True
            got|={e for e in need if f[e]==c}
            if got==need: break
        if not any_: continue
        tot+=1
        if got!=need: bad+=1; ex.append((x,y,sorted(need-got)))
    print(path.split('/')[-1],idx,'n',n,'ordered colourable pairs',tot,'SF failures',bad,ex[:4],flush=True)
