"""Strong 6-edge-colourability of truncations T(G) via SAT (pysat / CaDiCaL 1.9.5).

T(G): vertex (v, eid) for each incidence of v with edge eid of G (multigraphs allowed,
loops not); triangle on the 3 incidences at v; edge (u,eid)-(v,eid) for each eid=uv.
Strong colouring: proper colouring of L(T)^2 (edges sharing a vertex, or joined by an edge, differ).
"""
import sys, itertools, json, time
import networkx as nx
from pysat.solvers import Solver

def truncation(edges):
    """edges: list of (u,v) pairs of a cubic multigraph (no loops). Returns (TV, TE, tri0)
    TE: list of pairs of T-vertex ids; tri0 = indices in TE of a 6-clique (triangle at the first vertex + its 3 pendant edges)."""
    inc = {}
    for i, (u, v) in enumerate(edges):
        assert u != v
        inc.setdefault(u, []).append(i)
        inc.setdefault(v, []).append(i)
    for v in inc:
        assert len(inc[v]) == 3, "not cubic"
    vid = {}
    for v in inc:
        for i in inc[v]:
            vid[(v, i)] = len(vid)
    TE = []
    tri = {}
    for v in inc:
        a, b, c = inc[v]
        tri[v] = []
        for x, y in ((a, b), (a, c), (b, c)):
            tri[v].append(len(TE)); TE.append((vid[(v, x)], vid[(v, y)]))
    pend = {}
    for i, (u, v) in enumerate(edges):
        pend[i] = len(TE); TE.append((vid[(u, i)], vid[(v, i)]))
    v0 = next(iter(inc))
    clique = tri[v0] + [pend[i] for i in inc[v0]]
    return len(vid), TE, clique

def conflicts(nv, TE):
    """pairs (i<j) of T-edges at distance <=1 in L(T): share a vertex or joined by an edge."""
    adj = [set() for _ in range(nv)]
    for a, b in TE:
        adj[a].add(b); adj[b].add(a)
    edge_index = {}
    for k, (a, b) in enumerate(TE):
        edge_index[frozenset((a, b))] = k
    inc = [[] for _ in range(nv)]
    for k, (a, b) in enumerate(TE):
        inc[a].append(k); inc[b].append(k)
    conf = set()
    for k, (a, b) in enumerate(TE):
        # closed neighbourhood of the edge's endpoints: any edge touching N[a] u N[b]
        nb = {a, b} | adj[a] | adj[b]
        for w in nb:
            for j in inc[w]:
                if j != k:
                    conf.add((min(j, k), max(j, k)))
    return conf

def build_cnf(nv, TE, clique, k):
    m = len(TE)
    var = lambda e, c: e * k + c + 1
    cls = []
    for e in range(m):
        cls.append([var(e, c) for c in range(k)])
    for (i, j) in conflicts(nv, TE):
        for c in range(k):
            cls.append([-var(i, c), -var(j, c)])
    # symmetry breaking: the 6-clique gets colours 0..5
    for idx, e in enumerate(clique[:k]):
        cls.append([var(e, idx)])
    return m * k, cls

def solve(edges, k=6, want_model=False, solver='cadical195'):
    nv, TE, clique = truncation(edges)
    nvars, cls = build_cnf(nv, TE, clique, k)
    with Solver(name=solver, bootstrap_with=cls) as s:
        r = s.solve()
        st = s.accum_stats() if hasattr(s, 'accum_stats') else {}
        model = s.get_model() if (r and want_model) else None
    col = None
    if model:
        mset = set(x for x in model if x > 0)
        col = [next(c for c in range(k) if e * k + c + 1 in mset) for e in range(len(TE))]
    return r, st, (TE, col)

def props(G):
    br = list(nx.bridges(G))
    bip = nx.is_bipartite(G)
    clawfree = all(any(G.has_edge(a, b) for a, b in itertools.combinations(list(G[v]), 2)) for v in G)
    tri = sum(nx.triangles(G).values()) // 3
    return dict(nbridges=len(br), bip=bip, clawfree=clawfree, ntri=tri)

def main():
    # reads graph6 from stdin; writes JSON lines summary
    n = int(sys.argv[1]); tag = sys.argv[2]; out = sys.argv[3]
    counts = {}
    unsat = []
    bridged_stats = []
    t0 = time.time(); N = 0
    hist = {}
    for line in sys.stdin.buffer:
        line = line.strip()
        if not line: continue
        G = nx.from_graph6_bytes(line)
        N += 1
        p = props(G)
        r, st, _ = solve(list(G.edges()))
        key = ("bridged" if p['nbridges'] else "bridgeless") + "|" + ("bip" if p['bip'] else "nonbip") + "|" + ("clawfree" if p['clawfree'] else "claw") + "|" + ("6" if r else "7+")
        counts[key] = counts.get(key, 0) + 1
        cf = st.get('conflicts', -1)
        hk = (bool(p['nbridges']), cf)
        hist[str(hk)] = hist.get(str(hk), 0) + 1
        if not r:
            unsat.append(dict(g6=line.decode(), **p))
            sys.stderr.write("UNSAT %s\n" % line.decode()); sys.stderr.flush()
        if p['nbridges']:
            bridged_stats.append((line.decode(), p['nbridges'], p['ntri'], cf, st.get('decisions', -1)))
    json.dump(dict(n=n, tag=tag, N=N, secs=time.time() - t0, counts=counts, unsat=unsat,
                   conflict_hist=hist, bridged=bridged_stats if len(bridged_stats) < 200000 else None), open(out, 'w'))

if __name__ == '__main__':
    main()
