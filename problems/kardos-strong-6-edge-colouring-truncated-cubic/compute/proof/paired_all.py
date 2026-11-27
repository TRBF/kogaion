import sys, networkx as nx
from paired import *
fn=sys.argv[1]
tot=0; badtau=0; graphs_with_bad=0; ex=[]
for line in open(fn):
    G=nx.from_graph6_bytes(line.strip().encode())
    E,inc,cols=edge_colourings(G)
    b=0
    for tau in cols:
        tot+=1
        if not solve_paired(G,E,inc,tau): b+=1
    badtau+=b
    if b: graphs_with_bad+=1; ex.append((line.strip(),b,len(cols)))
print(fn,"taus",tot,"bad taus",badtau,"graphs with some bad tau",graphs_with_bad)
for e in ex[:10]: print(e)
