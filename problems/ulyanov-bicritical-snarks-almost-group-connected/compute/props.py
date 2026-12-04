"""Graph properties, computed independently of the House of Graphs metadata:
girth, cyclic edge-connectivity >= 4, 3-edge-colourability (SAT), bicriticality, criticality."""
import itertools
import networkx as nx
from pysat.solvers import Solver


def girth(G):
    return nx.girth(G)


def colourable(G, removed=()):
    rem = set(removed)
    edges = [e for e in G.edges() if e[0] not in rem and e[1] not in rem]
    var = {}
    for i, e in enumerate(edges):
        for c in range(3):
            var[(e, c)] = 3 * i + c + 1
    cl = []
    inc = {}
    for e in edges:
        cl.append([var[(e, c)] for c in range(3)])
        for v in e:
            inc.setdefault(v, []).append(e)
    for v, es in inc.items():
        for e1, e2 in itertools.combinations(es, 2):
            for c in range(3):
                cl.append([-var[(e1, c)], -var[(e2, c)]])
    if edges:
        # symmetry break: colour of first edge = 0
        cl.append([var[(edges[0], 0)]])
    with Solver(name='cadical153', bootstrap_with=cl) as s:
        return s.solve()


def cyclically_4_edge_connected(G):
    """True iff no edge cut of size <= 3 separates two components that both contain a cycle."""
    n = G.number_of_nodes()
    edges = list(G.edges())
    for k in (1, 2, 3):
        for cut in itertools.combinations(range(len(edges)), k):
            cs = set(cut)
            p = list(range(n))

            def f(x):
                while p[x] != x:
                    p[x] = p[p[x]]
                    x = p[x]
                return x
            for i, (a, b) in enumerate(edges):
                if i in cs:
                    continue
                ra, rb = f(a), f(b)
                if ra != rb:
                    p[ra] = rb
            roots = {}
            for v in range(n):
                r = f(v)
                roots.setdefault(r, [0, 0])
                roots[r][0] += 1
            if len(roots) < 2:
                continue
            for i, (a, b) in enumerate(edges):
                if i not in cs:
                    roots[f(a)][1] += 1
            if sum(1 for r in roots.values() if r[1] >= r[0]) >= 2:
                return False
    return True


def bicritical_info(G):
    """Returns (bicritical, critical, list of pairs {u,v} with G-u-v NOT 3-edge-colourable)."""
    bad_pairs = []
    for u, v in itertools.combinations(sorted(G.nodes()), 2):
        if not colourable(G, (u, v)):
            bad_pairs.append((u, v))
    crit = all(not G.has_edge(u, v) for u, v in bad_pairs)
    return len(bad_pairs) == 0, crit, bad_pairs
