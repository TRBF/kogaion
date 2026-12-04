"""V1 independent property checker: cubic, girth, cyclic 4-edge-connectivity,
3-edge-colourability, bicriticality.  Own code, no lab imports."""
import sys, itertools, json
import networkx as nx
from pysat.solvers import Solver


def read_g6(path):
    out = []
    with open(path, 'rb') as fh:
        for line in fh:
            line = line.strip()
            if not line or line.startswith(b'>>'):
                continue
            out.append((line.decode(), nx.from_graph6_bytes(line)))
    return out


def girth(G):
    best = 10**9
    for s in G:
        dist = {s: 0}; par = {s: None}; q = [s]; i = 0
        while i < len(q):
            u = q[i]; i += 1
            for w in G[u]:
                if w not in dist:
                    dist[w] = dist[u] + 1; par[w] = u; q.append(w)
                elif par[u] != w:
                    best = min(best, dist[u] + dist[w] + 1)
    return best


def cyc4(G):
    """True iff no edge cut of size <= 3 separates two cycle-containing parts.
    Checks all edge sets of size <= 3 that disconnect G (pair + bridge)."""
    E = list(G.edges())
    def bad_after(removed):
        H = G.copy(); H.remove_edges_from(removed)
        cyc = 0
        for comp in nx.connected_components(H):
            sub = H.subgraph(comp)
            if sub.number_of_edges() >= sub.number_of_nodes():
                cyc += 1
        return cyc >= 2
    if not nx.is_connected(G):
        return False
    for k in range(0, 3):
        for rem in itertools.combinations(E, k):
            H = G.copy(); H.remove_edges_from(rem)
            if not nx.is_connected(H):
                if bad_after(rem):
                    return False
            if k == 2:
                for b in nx.bridges(H):
                    if bad_after(list(rem) + [b]):
                        return False
    return True


class ColSAT:
    """3-edge-colouring with vertex-presence selectors."""
    def __init__(self, G):
        self.G = G
        self.nodes = list(G.nodes())
        self.E = [tuple(e) for e in G.edges()]
        n = len(self.nodes)
        self.pv = {v: i + 1 for i, v in enumerate(self.nodes)}
        base = n
        self.x = {}
        for i, e in enumerate(self.E):
            for c in range(3):
                self.x[(i, c)] = base + 3 * i + c + 1
        self.s = Solver(name='g4')
        inc = {v: [] for v in self.nodes}
        for i, (u, v) in enumerate(self.E):
            inc[u].append(i); inc[v].append(i)
            self.s.add_clause([-self.pv[u], -self.pv[v]] + [self.x[(i, c)] for c in range(3)])
            for c1 in range(3):
                for c2 in range(c1 + 1, 3):
                    self.s.add_clause([-self.x[(i, c1)], -self.x[(i, c2)]])
        for v in self.nodes:
            for a, b in itertools.combinations(inc[v], 2):
                for c in range(3):
                    self.s.add_clause([-self.x[(a, c)], -self.x[(b, c)]])

    def colourable(self, removed=()):
        ass = [(-self.pv[v] if v in removed else self.pv[v]) for v in self.nodes]
        return self.s.solve(assumptions=ass)


def analyse(G):
    cubic = all(d == 3 for _, d in G.degree())
    g = girth(G)
    c4 = cyc4(G)
    cs = ColSAT(G)
    col = cs.colourable()
    bic = None; noncol_pairs = []
    if not col:
        for u, v in itertools.combinations(G.nodes(), 2):
            if not cs.colourable((u, v)):
                noncol_pairs.append((u, v))
                break
        bic = (len(noncol_pairs) == 0)
    return dict(cubic=cubic, girth=g, cyc4=c4, colourable=col, bicritical=bic,
                witness_pair=noncol_pairs[0] if noncol_pairs else None)


if __name__ == '__main__':
    path = sys.argv[1]
    res = []
    for g6, G in read_g6(path):
        r = analyse(G); r['g6'] = g6
        print(json.dumps(r), flush=True)
