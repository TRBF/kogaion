"""Strategy D scratch: enumerate realizations of c(1_x+1_y) (Z2^2, colours 0,1,2 ~ nonzero elems)
and compute Kempe components. Realization = nz f, all v not in {x,y} rainbow, x,y same defect type."""
import itertools, networkx as nx

def ekey(a,b): return (a,b) if a<b else (b,a)

def colourings(G, removed):
    """all proper 3-edge-colourings of G - removed (generator of dicts), first edge colour fixed? no: all."""
    H = G.subgraph([v for v in G if v not in removed])
    order=[]; seen=set()
    for comp in nx.connected_components(H):
        for e in nx.edge_bfs(H.subgraph(comp)):
            t=ekey(*e[:2])
            if t not in seen: seen.add(t); order.append(t)
    used={v:0 for v in G}; col={}
    def rec(i):
        if i==len(order):
            yield dict(col); return
        u,v=order[i]
        for c in range(3):
            if (used[u]>>c)&1 or (used[v]>>c)&1: continue
            col[(u,v)]=c; used[u]|=1<<c; used[v]|=1<<c
            yield from rec(i+1)
            used[u]&=~(1<<c); used[v]&=~(1<<c); del col[(u,v)]
    yield from rec(0)

def realizations(G, x, y):
    """yield (f, c) for every realization f of c(1_x+1_y) (all c)."""
    adj={v:list(G[v]) for v in G}; rem={x,y}
    for col in colourings(G, rem):
        used={v:0 for v in G}
        for (a,b),c in col.items(): used[a]|=1<<c; used[b]|=1<<c
        fixed=dict(col); choices=[]
        for w in G:
            if w in rem: continue
            nb=[u for u in adj[w] if u in rem]
            if not nb: continue
            miss=[c for c in range(3) if not (used[w]>>c)&1]
            es=[ekey(w,u) for u in nb]
            if len(es)==1: fixed[es[0]]=miss[0]
            else: choices.append((es,miss))
        for perm in itertools.product([0,1],repeat=len(choices)):
            f=dict(fixed)
            for (es,miss),p in zip(choices,perm):
                f[es[0]]=miss[p]; f[es[1]]=miss[1-p]
            if G.has_edge(x,y):
                for c in range(3):
                    g=dict(f); g[ekey(x,y)]=c
                    if bnd(G,g,x)==c and bnd(G,g,y)==c: yield g,c
            else:
                bx=bnd(G,f,x)
                if bx is not None and bx>=0: yield f,bx

def bnd(G,f,v):
    """Z2^2 boundary at v: -1 if rainbow (0), else defect type."""
    cnt=[0,0,0]
    for u in G[v]: cnt[f[ekey(u,v)]]+=1
    odd=[i for i in range(3) if cnt[i]%2]
    return odd[0] if len(odd)==1 else -1

def comp(G,f,s,cols):
    S={s}; st=[s]
    while st:
        a=st.pop()
        for u in G[a]:
            if u not in S and f[ekey(a,u)] in cols: S.add(u); st.append(u)
    return S

def kc_cover(G,x,y,stop_full=True):
    n=G.number_of_nodes(); cover={x,y}; nreal=0
    for f,c in realizations(G,x,y):
        nreal+=1
        for d in range(3):
            if d==c: continue
            cover|=comp(G,f,x,set(range(3))-{d})
        if stop_full and len(cover)==n: break
    return cover,nreal
