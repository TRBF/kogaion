import sys, itertools, networkx as nx
from lib import *
def E(a,b): return (a,b) if a<b else (b,a)
def comp(G,f,z,cols):
    seen={z}; st=[z]
    while st:
        a=st.pop()
        for u in G[a]:
            if f[E(a,u)] in cols and u not in seen:
                seen.add(u); st.append(u)
    return seen
def main():
 for n in map(int,sys.argv[1:]):
    for gi,G in enumerate(load(n)):
        minmax=1; allfix=True; cnt_bad=0
        cache={}
        for x,y,z in itertools.combinations(G.nodes(),3):
            if G.has_edge(x,y) or G.has_edge(x,z) or G.has_edge(y,z): continue
            mx=0
            for (a,b,c) in [(x,y,z),(x,z,y),(y,z,x)]:
                key=(a,b)
                if key not in cache: cache[key]=colourings(G,(a,b))
                cols=cache[key]; ok=0
                for col in cols:
                    f=extend(G,col,a,b)
                    cnt=[0,0,0]
                    for u in G[a]: cnt[f[E(a,u)]]+=1
                    p=[i for i in range(3) if cnt[i]%2][0]
                    good=any(({a,b}&comp(G,f,c,{p,t})) for t in range(3) if t!=p)
                    ok+=bool(good)
                    if not good:
                        cnt_bad+=1
                        # try Kempe switch at z on {p,t} cycle, then test
                        fixed=False
                        for t in range(3):
                            if t==p: continue
                            C=comp(G,f,c,{p,t})
                            g=dict(f)
                            for e in g:
                                if e[0] in C and e[1] in C and g[e] in (p,t): g[e]=p+t-g[e]
                            if any(({a,b}&comp(G,g,c,{p,s})) for s in range(3) if s!=p): fixed=True
                        allfix&=fixed
                mx=max(mx,ok/len(cols))
            minmax=min(minmax,mx)
        print(n,gi,'min over triples of max over pairs fraction',round(minmax,3),'bad cols',cnt_bad,'all bad fixed by one z-cycle switch',allfix,flush=True)
if __name__=="__main__": main()
