"""Test KC2x: for pair x,y and z,w outside, exists realization f0 of 1(1_x+1_y) and d in {2,3}
with z,w both in comp_x(H_d(f0)).   [=> GKC for all 3-supports, Lemma E7]
and KC2cyc: exists realization f0 of 1(1_x+1_y) with z,w on a common cycle of H_1(f0).
[=> constant 4-support 1_{x,y,z,w} admissible]
Exact enumeration of realizations (limit large). Usage: kc2.py file.g6 index npairs seed"""
import sys, random, itertools
import networkx as nx
from ekc import setup, realizations, components
path, gi, ns, seed = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
lines=[l.strip() for l in open(path,'rb') if l.strip()]
G=nx.convert_node_labels_to_integers(nx.from_graph6_bytes(lines[gi]))
S=setup(G); n=S[0]
pairs=list(itertools.combinations(range(n),2)); rnd=random.Random(seed)
if ns<len(pairs): pairs=rnd.sample(pairs,ns)
fx=fc=tot=0; maxR=0
for x,y in pairs:
    b=[0]*n; b[x]=b[y]=1
    R=realizations(S,b,200000); maxR=max(maxR,len(R))
    C0s=[]; cyc=[]
    for f in R:
        for d in (2,3):
            comps,lab=components(S,f,d); C0s.append(comps[lab[x]])
        comps,lab=components(S,f,1); cyc.append(comps)
    rest=[v for v in range(n) if v not in (x,y)]
    for z,w in itertools.combinations(rest,2):
        m=(1<<z)|(1<<w); tot+=1
        if not any(c&m==m for c in C0s): fx+=1
        if not any(any(c&m==m for c in comps) for comps in cyc): fc+=1
print('graph',gi,'n',n,'pairs',len(pairs),'(z,w) tests',tot,'KC2x fails',fx,'KC2cyc fails',fc,'max#real',maxR,flush=True)
