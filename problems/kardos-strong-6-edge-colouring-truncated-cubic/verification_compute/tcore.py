"""Independent core: truncation, strong-conflict graph (computed from distances in the actual graph,
NOT from Lemma 0.1), and a DSATUR backtracking strong 6-colouring search with optional precolouring/domains."""
import itertools, sys
sys.setrecursionlimit(100000)

def truncate(adj_edges, n, poles=()):
    """adj_edges: list of (u,v) simple graph edges on vertices 0..n-1.
    Returns (vertices, edges) of aug-T: ports (v,i) for each incidence; pendant edges at poles to leaves.
    Also returns dict pendant[p] = edge index, port_of[(v,edge_id)]."""
    ports = {}
    inc = {v: [] for v in range(n)}
    for k,(u,v) in enumerate(adj_edges):
        inc[u].append(('e',k)); inc[v].append(('e',k))
    for p in poles: inc[p].append(('pend',p))
    E = []
    for v in range(n):
        assert len(inc[v]) == 3, (v, inc[v])
        P = [(v,x) for x in inc[v]]
        for a,b in itertools.combinations(P,2): E.append((a,b))
    for k,(u,v) in enumerate(adj_edges):
        E.append(((u,('e',k)),(v,('e',k))))
    pend = {}
    for p in poles:
        pend[p] = len(E); E.append(((p,('pend',p)),('leaf',p)))
    return E, pend

def conflict_graph(E):
    """strong conflicts: share endpoint, or an edge of the graph joins an endpoint of one to endpoint of other."""
    nb = {}
    for a,b in E:
        nb.setdefault(a,set()).add(b); nb.setdefault(b,set()).add(a)
    m = len(E); C = [set() for _ in range(m)]
    for i in range(m):
        a,b = E[i]
        closed = {a,b} | nb[a] | nb[b]
        for j in range(m):
            if j!=i:
                c,d = E[j]
                if c in closed or d in closed: C[i].add(j)
    return C

def colour(C, dom=None, ncol=6):
    """return a colouring list or None. dom: list of sets (allowed colours)."""
    m = len(C)
    dom = [set(range(ncol)) if dom is None or dom[i] is None else set(dom[i]) for i in range(m)] if dom is not None else [set(range(ncol)) for _ in range(m)]
    col = [-1]*m
    def rec(left):
        if not left: return True
        # pick most constrained
        best=None; bs=None
        for i in left:
            av = dom[i] - {col[j] for j in C[i] if col[j]>=0}
            if best is None or len(av) < len(bs):
                best, bs = i, av
                if len(av) == 0: return False
        for c in sorted(bs):
            col[best] = c
            left.remove(best)
            if rec(left): return True
            left.add(best)
            col[best] = -1
        return False
    if rec(set(range(m))): return col
    return None

def check(C, col):
    return all(col[i]!=col[j] for i in range(len(C)) for j in C[i])
