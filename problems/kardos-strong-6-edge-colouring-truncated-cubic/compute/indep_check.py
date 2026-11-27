"""Independent check (different code path): T(G) built via networkx MultiGraph edge keys,
L(T)^2 via nx.line_graph + nx.power, chromatic number tested with OR-tools CP-SAT
(AllDifferent-free formulation: integer colour vars with != constraints) and with a
plain DSATUR-ordered backtracking colourer."""
import sys, networkx as nx
from ortools.sat.python import cp_model

def trunc_nx(G):
    """G: nx.MultiGraph cubic. T vertices: (v, (u,w,key)) canonical edge tuple."""
    T = nx.Graph()
    ports = {v: [] for v in G}
    for (u, w, key) in G.edges(keys=True):
        e = (min(u, w), max(u, w), key) if u != w else None
        ports[u].append((u, e)); ports[w].append((w, e))
        T.add_edge((u, e), (w, e))
    for v, P in ports.items():
        assert len(P) == 3
        for i in range(3):
            for j in range(i + 1, 3):
                T.add_edge(P[i], P[j])
    return T

def square_line(T):
    L = nx.line_graph(T)
    return nx.power(L, 2)

def cpsat_colourable(H, k, tlimit=600):
    m = cp_model.CpModel()
    nodes = list(H.nodes())
    x = {v: m.NewIntVar(0, k - 1, str(i)) for i, v in enumerate(nodes)}
    for a, b in H.edges():
        m.Add(x[a] != x[b])
    # symmetry: max clique colours fixed
    cl = max(nx.find_cliques(H), key=len)
    for i, v in enumerate(cl[:k]):
        m.Add(x[v] == i)
    s = cp_model.CpSolver(); s.parameters.max_time_in_seconds = tlimit; s.parameters.num_workers = 2
    r = s.Solve(m)
    if r in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        col = {v: s.Value(x[v]) for v in nodes}
        assert all(col[a] != col[b] for a, b in H.edges())
        return True
    if r == cp_model.INFEASIBLE:
        return False
    return None

def backtrack_colourable(H, k):
    nodes = list(H.nodes()); adj = {v: set(H[v]) for v in nodes}
    col = {}
    cl = max(nx.find_cliques(H), key=len)
    for i, v in enumerate(cl[:k]): col[v] = i
    def pick():
        best = None; bs = -1
        for v in nodes:
            if v in col: continue
            sat = len({col[u] for u in adj[v] if u in col})
            if sat > bs: best, bs = v, sat
        return best
    def rec():
        v = pick()
        if v is None: return True
        used = {col[u] for u in adj[v] if u in col}
        for c in range(k):
            if c not in used:
                col[v] = c
                if rec(): return True
                del col[v]
        return False
    return rec()

def check(G, k=6):
    H = square_line(trunc_nx(nx.MultiGraph(G)))
    return cpsat_colourable(H, k), backtrack_colourable(H, k)

if __name__ == '__main__':
    K4 = nx.MultiGraph(nx.complete_graph(4))
    M = nx.MultiGraph([(1,2),(1,2),(0,1),(0,2),(4,5),(4,5),(3,4),(3,5),(0,3)])
    bond = nx.MultiGraph([(0,1),(0,1),(0,1)])
    print('K4 6:', check(K4)); print('TanwarM 6:', check(M), '7:', check(M, 7)); print('bond 8:', check(bond, 8), '9:', check(bond, 9))
    for line in sys.argv[1:]:
        G = nx.from_graph6_bytes(line.encode()); print(line, check(G))
