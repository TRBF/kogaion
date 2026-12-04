import sys, itertools, random, networkx as nx
from lib import *
from exp2 import E, comp
random.seed(int(sys.argv[3]) if len(sys.argv)>3 else 0)
n=int(sys.argv[1]); ng=int(sys.argv[2])
gs=load(n)
for gi in random.sample(range(len(gs)),min(ng,len(gs))):
    G=gs[gi]
    pairs=[(a,b) for a,b in itertools.combinations(G.nodes(),2) if not G.has_edge(a,b)]
    random.shuffle(pairs)
    nb=0; nfail=0; ncol=0
    for (a,b) in pairs[:15]:
        cols=colourings(G,(a,b),limit=3000)
        for col in cols:
            f=extend(G,col,a,b)
            cnt=[0,0,0]
            for u in G[a]: cnt[f[E(a,u)]]+=1
            p=[i for i in range(3) if cnt[i]%2][0]
            for c in G.nodes():
                if c in (a,b) or G.has_edge(c,a) or G.has_edge(c,b): continue
                ncol+=1
                good=any(({a,b}&comp(G,f,c,{p,t})) for t in range(3) if t!=p)
                if good: continue
                nb+=1
                fixed=False
                for t in range(3):
                    if t==p: continue
                    C=comp(G,f,c,{p,t})
                    g=dict(f)
                    for e in g:
                        if e[0] in C and e[1] in C and g[e] in (p,t): g[e]=p+t-g[e]
                    if any(({a,b}&comp(G,g,c,{p,s})) for s in range(3) if s!=p): fixed=True
                nfail+= not fixed
    print(n,gi,'(col,z) tested',ncol,'bad',nb,'not fixed by one switch',nfail,flush=True)
