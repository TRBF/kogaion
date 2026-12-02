import networkx as nx, itertools, sys
HOG='/Users/charlesdelort/kogaion/problems/ulyanov-bicritical-snarks-almost-group-connected/compute/data_hog/'
def load(n):
    gs=[]
    for line in open(HOG+f'4_vertex_critical_snarks.{n}.g6','rb'):
        line=line.strip()
        if line: gs.append(nx.from_graph6_bytes(line))
    return gs
def colourings(G, removed, limit=None):
    """enumerate proper 3-edge-colourings of G-removed, colours 0,1,2, first edge fixed to 0 and
    second-colour symmetry broken loosely (we just fix first edge colour 0)."""
    rem=set(removed)
    edges=[tuple(sorted(e)) for e in G.edges() if e[0] not in rem and e[1] not in rem]
    # order edges by BFS
    H=G.subgraph([v for v in G if v not in rem])
    order=[]; seen=set()
    for e in nx.edge_bfs(H):
        t=tuple(sorted(e[:2]))
        if t not in seen: seen.add(t); order.append(t)
    for e in edges:
        if e not in seen: order.append(e); seen.add(e)
    col={}
    used={v:set() for v in G}
    out=[]
    def rec(i):
        if limit and len(out)>=limit: return
        if i==len(order):
            out.append(dict(col)); return
        u,v=order[i]
        cs=[0] if i==0 else ([0,1] if i==1 else [0,1,2])
        for c in range(3):
            if i==0 and c!=0: continue
            if c in used[u] or c in used[v]: continue
            col[order[i]]=c; used[u].add(c); used[v].add(c)
            rec(i+1)
            used[u].discard(c); used[v].discard(c); del col[order[i]]
    rec(0)
    return out
def extend(G, col, x, y):
    """extend colouring of G-x-y to f on all edges: dangling edges get missing colours. returns f dict."""
    f=dict(col)
    for w in G:
        if w in (x,y): continue
        miss=[c for c in range(3) if all(col.get(tuple(sorted((w,u))),-1)!=c for u in G[w])]
        nb=[u for u in G[w] if u in (x,y)]
        assert len(miss)==len(nb)
        for u,c in zip(nb,miss): f[tuple(sorted((w,u)))]=c
    if G.has_edge(x,y): f[tuple(sorted((x,y)))]=None
    return f
