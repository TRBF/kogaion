import itertools, sys
import verify_lemmas as V
from lib import load
for n in map(int,sys.argv[1:]):
    for G in load(n):
        cnt=0
        for x in G:
            for z in G[x]:
                for y in G:
                    if y in (x,z) : continue
                    f=V.realization2(G,x,y,1); p=V.bd(G,f)[x]; m=f[V.E(x,z)]
                    e=[e for e in (1,2,3) if e!=m and (p==m or e==p)][0]
                    f[V.E(x,z)]=e; b=V.bd(G,f)
                    assert sorted([b[x],b[y],b[z]])==[1,2,3] and sum(1 for v in G if b[v])==3; cnt+=1
                    # Lemma P: alpha(1_x+1_y)+beta(1_u+1_v), u~v disjoint, beta!=alpha
        for x,y in itertools.combinations(G.nodes(),2):
            for u,v in G.edges():
                if {u,v}&{x,y}: continue
                for beta in (2,3):
                    f=V.realization2(G,x,y,1)
                    if f[V.E(u,v)]==beta: f={e:(c if c==1 else c^1) for e,c in f.items()}  # swap 2<->3
                    f[V.E(u,v)]^=beta; b=V.bd(G,f)
                    assert all(f.values()) and b[x]==b[y]==1 and b[u]==b[v]==beta and sum(1 for q in G if b[q])==4; cnt+=1
        print(n,'ADJ + LemmaP instances verified',cnt)
