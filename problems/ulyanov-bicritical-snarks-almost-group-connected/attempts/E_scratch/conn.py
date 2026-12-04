"""For each pair x,y: min over realizations f0 of 1(1_x+1_y) and d in {2,3} of #cycle components of H_d(f0).
0 means H_d(f0) is connected (spanning x-y component) -> EKC trivially true for every T'.
Usage: conn.py file.g6 index npairs seed"""
import sys, random, itertools
import networkx as nx
from ekc import setup, pair_data
path, gi, ns, seed = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
lines=[l.strip() for l in open(path,'rb') if l.strip()]
G=nx.convert_node_labels_to_integers(nx.from_graph6_bytes(lines[gi]))
S=setup(G); n=S[0]
pairs=list(itertools.combinations(range(n),2))
rnd=random.Random(seed)
if ns<len(pairs): pairs=rnd.sample(pairs,ns)
hist={}
for x,y in pairs:
    R,data=pair_data(S,x,y,100000)
    m=min(len(c) for c in data) if data else None
    hist[m]=hist.get(m,0)+1
print('graph',gi,'n',n,'min#cycles histogram over pairs',hist,flush=True)
