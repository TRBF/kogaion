"""For each pair x,y and each 'defect matching' M = f^{-1}(c) of a realization f of c(1_x+1_y),
compute the union of K_d(f) over all realizations with that same M (cycle flips) and both d.
Report how many M give full cover. Usage: single_M.py file.g6 idx maxpairs"""
import sys, itertools, random, networkx as nx
from kc_lib import *
path=sys.argv[1]; idx=int(sys.argv[2]); maxp=int(sys.argv[3])
lines=[l.strip() for l in open(path,'rb') if l.strip()]
G=nx.convert_node_labels_to_integers(nx.from_graph6_bytes(lines[idx])); n=G.number_of_nodes()
pairs=list(itertools.combinations(range(n),2)); random.seed(1); random.shuffle(pairs)
tot=full=0; worst=n
for x,y in pairs[:maxp]:
    groups={}
    for f,c in realizations(G,x,y):
        M=frozenset(e for e,v in f.items() if v==c)
        U=groups.setdefault(M,{x,y})
        for d in range(3):
            if d!=c: U|=comp(G,f,x,set(range(3))-{d})
    for M,U in groups.items():
        tot+=1; full+= len(U)==n; worst=min(worst,len(U))
print(path.split('/')[-1],idx,'n',n,'matchings',tot,'full-cover',full,'worst',worst)
