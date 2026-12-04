import itertools, networkx as nx, sys
import verify_lemmas as V
from lib import load, colourings, extend
cnt=[0,0]
orig=V.realization2
def D2col(G,x,y,z,w,k):
    V.realization2=lambda G,a,b,c,which=0: orig(G,a,b,c,which=k)
    try: return V.D2(G,x,y,z,w)
    finally: V.realization2=orig
# instrument: count fail-pattern occurrences
for n in map(int,sys.argv[1:]):
    for G in load(n):
        tot=0; kem=0
        for x,z in itertools.combinations(G.nodes(),2):
            for w in nx.common_neighbors(G,x,z):
                for y in G.nodes():
                    if y in (x,z,w) or G.has_edge(x,y) or G.has_edge(z,y): continue
                    ncol=len(colourings(G,(w,y)))
                    for k in range(min(ncol,6)):
                        f=orig(G,w,y,1,which=k); b=V.bd(G,f)
                        if f[V.E(w,x)]==f[V.E(w,z)]!=b[w]: kem+=1
                        D2col(G,x,y,z,w,k); tot+=1
        print(n,'D2 runs',tot,'of which Kempe branch',kem,flush=True)
