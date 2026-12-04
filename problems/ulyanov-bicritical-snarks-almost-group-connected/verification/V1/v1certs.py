"""V1 independent spot-check of Item 6 certificates (own encoding, own enumeration)."""
import itertools, sys
import networkx as nx
from pysat.solvers import Solver
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from v1props import girth, cyc4, ColSAT

Z22, Z4 = 'Z22', 'Z4'


def realizations(G, b, A, limit=None):
    """Enumerate all nz f: E->A with boundary b (orientation u<v for Z4).
    Encoding: var x[e,a] for a in 1..3, exactly one; at each vertex, forbid
    every combination of incident values whose signed sum != b(v)."""
    E = sorted(tuple(sorted(e)) for e in G.edges())
    x = {(i, a): 3 * i + a for i in range(len(E)) for a in (1, 2, 3)}
    s = Solver(name='cd15')
    for i in range(len(E)):
        s.add_clause([x[(i, a)] for a in (1, 2, 3)])
        for a, c in itertools.combinations((1, 2, 3), 2):
            s.add_clause([-x[(i, a)], -x[(i, c)]])
    for v in G.nodes():
        inc = [(i, (1 if E[i][0] == v else -1)) for i in range(len(E)) if v in E[i]]
        for vals in itertools.product((1, 2, 3), repeat=len(inc)):
            tot = 0
            for (i, sg), a in zip(inc, vals):
                tot = (tot ^ a) if A == Z22 else (tot + sg * a) % 4
            if tot != b.get(v, 0):
                s.add_clause([-x[(i, a)] for (i, _), a in zip(inc, vals)])
    out = []
    while s.solve():
        m = set(l for l in s.get_model() if l > 0)
        f = {E[i]: a for i in range(len(E)) for a in (1, 2, 3) if x[(i, a)] in m}
        out.append(f)
        s.add_clause([-x[(i, f[E[i]])] for i in range(len(E))])
        if limit and len(out) >= limit:
            break
    s.delete()
    return out


def comp_x(G, f, d, x):
    H = nx.Graph(); H.add_nodes_from(G.nodes())
    H.add_edges_from(e for e, a in f.items() if a != d)
    return nx.node_connected_component(H, x)


def info(G):
    cs = ColSAT(G)
    return dict(n=G.number_of_nodes(), cubic=all(d == 3 for _, d in G.degree()), girth=girth(G),
                ec=nx.edge_connectivity(G), cyc4=cyc4(G), colourable=cs.colourable()), cs


def kc_union(G, x, y):
    union = set(); nreal = 0
    for c in (1, 2, 3):
        R = realizations(G, {x: c, y: c}, Z22)
        nreal += len(R)
        for f in R:
            for d in (1, 2, 3):
                if d != c:
                    union |= comp_x(G, f, d, x)
    return nreal, union


def adm(G, b, A):
    return len(realizations(G, b, A, limit=1)) > 0


if __name__ == '__main__':
    # Certificate A
    G = nx.from_graph6_bytes(b'S????A?O@_D?BAD@BOF??OW?Ao?M?CA_?')
    I, cs = info(G); print('A info', I)
    print('A 2~15', G.has_edge(2, 15), 'G-2-15 col', cs.colourable((2, 15)),
          'G-2-6 col', cs.colourable((2, 6)), 'G-15-6 col', cs.colourable((15, 6)))
    nreal, U = kc_union(G, 2, 15)
    print('A realizations', nreal, 'missing', sorted(set(G) - U))
    print('A dist', nx.shortest_path_length(G, 6, 2), nx.shortest_path_length(G, 6, 15),
          nx.shortest_path_length(G, 18, 2), nx.shortest_path_length(G, 18, 15))
    for (p, q, r) in itertools.permutations((1, 2, 3)):
        print('A Z22', (p, q, r), adm(G, {2: p, 15: q, 6: r}, Z22))
    for vals in set(itertools.permutations((1, 1, 2))) | set(itertools.permutations((3, 3, 2))):
        print('A Z4', vals, adm(G, dict(zip((2, 15, 6), vals)), Z4))
    Gw = G.copy(); Gw.add_edges_from([(99, 2), (99, 15), (99, 6)])
    print('A G+w has nz Z22 flow', adm(Gw, {}, Z22))
    # Certificate B
    G = nx.from_graph6_bytes(b'[?_W@e?GG?G?_A??g?GCP?_O?KGG???G???A???Y??@???W?C?C???Bd????`??@')
    I, cs = info(G); print('B info', I)
    print('B G-0-1 col', cs.colourable((0, 1)), 'G-0-2 col', cs.colourable((0, 2)))
    nreal, U = kc_union(G, 0, 2)
    print('B realizations', nreal, 'missing', sorted(set(G) - U))
    for z in (1, 11):
        print('B Z22 {0,2,%d}' % z, adm(G, {0: 1, 2: 2, z: 3}, Z22),
              'Z4', adm(G, {0: 1, 2: 1, z: 2}, Z4))
    # Certificate C
    G = nx.from_graph6_bytes(b'Y?HI@eOGG??B_??@g???T?a??@k?????CO?????gO?????L@??O???E_')
    I, cs = info(G); print('C info', I)
    bic = all(cs.colourable((u, v)) for u, v in itertools.combinations(G.nodes(), 2))
    print('C bicritical', bic)
    R = realizations(G, {3: 1, 9: 1}, Z22)
    sep = sum(1 for f in R if 18 not in comp_x(G, f, 1, 10))
    print('C realizations', len(R), 'separating 10|18 in H_1:', sep)
    print('C 1*1_{3,9,10,18} admissible', adm(G, {3: 1, 9: 1, 10: 1, 18: 1}, Z22))
    # E2-equivalent: some realization of 1_{3,9,10,18} with 10,18 same comp of H_1?
    R4 = realizations(G, {3: 1, 9: 1, 10: 1, 18: 1}, Z22)
    print('C realizations of 4-set', len(R4), 'with 10~18 in H_1:',
          sum(1 for f in R4 if 18 in comp_x(G, f, 1, 10)))
