import sys, itertools, networkx as nx
from lib import *
def comp_has(G,f,z,cols,targets):
    seen={z}; st=[z]
    while st:
        a=st.pop()
        if a in targets: return True
        for u in G[a]:
            if f[tuple(sorted((a,u)))] in cols and u not in seen:
                seen.add(u); st.append(u)
    return False
def main():
  for n in map(int,sys.argv[1:]):
    for gi,G in enumerate(load(n)):
        worst=1.0; nbad_triples_allpairs=0; tot=0
        for x,y,z in itertools.combinations(G.nodes(),3):
            if G.has_edge(x,y) or G.has_edge(x,z) or G.has_edge(y,z): continue
            tot+=1
            anyok=False
            for (a,b,c) in [(x,y,z),(x,z,y),(y,z,x)]:
                cols=colourings(G,(a,b))
                ok=0
                for col in cols:
                    f=extend(G,col,a,b)
                    # p
                    cnt=[0,0,0]
                    for u in G[a]: cnt[f[tuple(sorted((a,u)))]]+=1
                    p=[i for i in range(3) if cnt[i]%2][0]
                    good=any(comp_has(G,f,c,{p,t},{a,b}) for t in range(3) if t!=p)
                    ok+=good
                fr=ok/len(cols); worst=min(worst,fr)
                if ok>0: anyok=True
            if not anyok: nbad_triples_allpairs+=1
        print(n,gi,'nonadj triples',tot,'min fraction over (triple,pair) of colourings OK',round(worst,3),'triples with no OK colouring any pair',nbad_triples_allpairs,flush=True)
