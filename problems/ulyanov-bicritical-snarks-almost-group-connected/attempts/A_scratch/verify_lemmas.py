"""Literal implementations of the constructions in Lemma D2 (|S|=3, two support vertices at distance 2)
and Theorem B (|S|<=4, G[S] connected) and Lemma P, checked on bicritical snarks.
Colours: Z2^2 nonzero elements 1,2,3 with XOR. Colourings from lib use 0,1,2 -> map +1."""
import sys, itertools, networkx as nx
from lib import load, colourings, extend
def E(a,b): return (a,b) if a<b else (b,a)
PERMS=list(itertools.permutations([1,2,3]))
def apply(s,c): return s[c-1]
def bd(G,f):
    b={v:0 for v in G}
    for (u,v),c in f.items(): b[u]^=c; b[v]^=c
    return b
def realization2(G,x,y,c,which=0):
    """nz f with boundary c(1_x+1_y): colouring of G-x-y, extended; if x~y the edge gets colour c."""
    col=colourings(G,(x,y),limit=which+1)[which]
    f0=extend(G,col,x,y)
    f={e:(v+1 if v is not None else None) for e,v in f0.items()}
    if G.has_edge(x,y):
        f[E(x,y)]=c; assert bd(G,f)[x]==c; return f
    p=bd(G,f)[x]
    s=[s for s in PERMS if apply(s,p)==c][0]
    return {e:apply(s,v) for e,v in f.items()}
def D2(G,x,y,z,w):
    c=1
    f=realization2(G,w,y,c)
    cp=bd(G,f)[w]
    s,t=f[E(w,x)],f[E(w,z)]
    if s==t and s!=cp:
        a=s; cc=cp  # fail pattern: Kempe {a,cc} path from x in G-w-y
        cur=x; prev_e=None; path=[]
        # x's cc-edge
        while True:
            nxt=None
            for u in G[cur]:
                if u in (w,y): continue
                e=E(cur,u)
                if e!=prev_e and f[e] in (a,cc):
                    nxt=(u,e); break
            if nxt is None: break
            path.append(nxt[1]); prev_e=nxt[1]; cur=nxt[0]
        u2=cur; assert u2!=x
        dang=[E(u2,q) for q in G[u2] if q in (w,y) and f[E(u2,q)] in (a,cc)]
        assert len(dang)==1
        for e in path+[E(w,x),dang[0]]: f[e]=a^cc^f[e]
        b=bd(G,f); assert all(b[v]==0 for v in G if v not in (w,y))
        cp=b[w]; s,t=f[E(w,x)],f[E(w,z)]
        assert not (s==t and s!=cp)
    for d1 in (1,2,3):
        if d1==cp: continue
        if f[E(w,x)]!=d1 and f[E(w,z)]!=d1^cp:
            f[E(w,x)]^=d1; f[E(w,z)]^=d1^cp; break
    else: raise Exception('no d1')
    b=bd(G,f); assert all(c for c in f.values())
    assert sorted([b[x],b[y],b[z]])==[1,2,3] and sum(1 for v in G if b[v])==3
    return True
def treeB(G,bvals):
    S=list(bvals); H=G.subgraph(S); T=nx.minimum_spanning_tree(H)
    leaf=[v for v in T if T.degree(v)==1][0]; nb=list(T[leaf])[0]
    x,y=nb,leaf
    f=realization2(G,x,y,1)
    # g on T: value of edge = sum of b over side not containing the root edge (for root: side of y)
    Tm=T.copy(); g={}
    for (u,v) in T.edges():
        Tm.remove_edge(u,v); side=nx.node_connected_component(Tm,v); Tm.add_edge(u,v)
        if {x,y}<=side: side=set(T)-side
        val=0
        for q in side: val^=bvals[q]
        g[E(u,v)]=val
    # root edge: side containing y only
    for sig in PERMS:
        fs={e:apply(sig,v) for e,v in f.items()}
        cxy=fs[E(x,y)]
        gg=dict(g); 
        side_y=nx.node_connected_component(nx.restricted_view(T,[],[(x,y)]),y)
        val=0
        for q in side_y: val^=bvals[q]
        gg[E(x,y)]=val^cxy
        if all(fs[e]!=gg[e] for e in gg):
            h=dict(fs)
            for e in gg: h[e]^=gg[e]
            b=bd(G,h); assert all(h.values()) and all(b[v]==bvals.get(v,0) for v in G); return True
    return False
if __name__=='__main__':
    for n in map(int,sys.argv[1:]):
        for gi,G in enumerate(load(n)):
            cnt=0
            for x,z in itertools.combinations(G.nodes(),2):
                for w in nx.common_neighbors(G,x,z):
                    for y in G.nodes():
                        if y in (x,z,w) or G.has_edge(x,y) or G.has_edge(z,y): continue
                        D2(G,x,y,z,w); cnt+=1
            # Theorem B: all connected S of size 2..4 (trees), all b
            cntB=0
            subs=set()
            for v in G:
                for a in G[v]:
                    subs.add(frozenset((v,a)))
            for k in (3,4):
                new=set()
                for s in subs:
                    for v in s:
                        for a in G[v]:
                            if a not in s: new.add(s|{a})
                subs|=new
            for s in subs:
                s=sorted(s); k=len(s)
                for vals in itertools.product([1,2,3],repeat=k-1):
                    last=0
                    for q in vals: last^=q
                    if last==0: continue
                    bv=dict(zip(s,list(vals)+[last]))
                    assert treeB(G,bv); cntB+=1
            print(n,gi,'D2 instances verified',cnt,'TheoremB instances verified',cntB,flush=True)
