"""Independent re-check of the negative certificates quoted in claims.md, item 6.
Written from scratch (networkx + pysat); does not import any lab module.
Z2^2 = {0,1,2,3} under XOR; Z4 = integers mod 4; edge (u,v), u<v, oriented u->v.
Usage: .venv/bin/python verify_certificates.py
"""
import itertools
import networkx as nx
from pysat.solvers import Solver


def load(g6):
    G = nx.from_graph6_bytes(g6.encode())
    return nx.convert_node_labels_to_integers(G)


def colourable(G, removed=()):
    rem = set(removed)
    E = [tuple(sorted(e)) for e in G.edges() if e[0] not in rem and e[1] not in rem]
    if not E:
        return True
    var = {(e, c): 3 * i + c + 1 for i, e in enumerate(E) for c in range(3)}
    cl = [[var[(e, c)] for c in range(3)] for e in E]
    inc = {}
    for e in E:
        for v in e:
            inc.setdefault(v, []).append(e)
    for v, es in inc.items():
        for e1, e2 in itertools.combinations(es, 2):
            for c in range(3):
                cl.append([-var[(e1, c)], -var[(e2, c)]])
    with Solver(name='glucose4', bootstrap_with=cl) as s:
        return s.solve()


def add(group, a, b):
    return a ^ b if group == 'Z22' else (a + b) % 4


def neg(group, a):
    return a if group == 'Z22' else (-a) % 4


def cnf(G, group, b):
    E = sorted(tuple(sorted(e)) for e in G.edges())
    var = {(e, a): 3 * i + a for i, e in enumerate(E) for a in (1, 2, 3)}
    cl = []
    for e in E:
        cl.append([var[(e, a)] for a in (1, 2, 3)])
        for a1, a2 in itertools.combinations((1, 2, 3), 2):
            cl.append([-var[(e, a1)], -var[(e, a2)]])
    for v in G.nodes():
        inc = [tuple(sorted((u, v))) for u in G[v]]
        for vals in itertools.product((1, 2, 3), repeat=len(inc)):
            s = 0
            for e, a in zip(inc, vals):
                s = add(group, s, a if e[0] == v else neg(group, a))
            if s != b[v]:
                cl.append([-var[(e, a)] for e, a in zip(inc, vals)])
    return E, var, cl


def admissible(G, group, b, solver='minisat22'):
    E, var, cl = cnf(G, group, b)
    with Solver(name=solver, bootstrap_with=cl) as s:
        return s.solve()


def all_realizations(G, b):
    """All nowhere-zero Z2^2 f with boundary b (Z2^2), by SAT with blocking clauses."""
    E, var, cl = cnf(G, 'Z22', b)
    out = []
    with Solver(name='glucose4', bootstrap_with=cl) as s:
        while s.solve():
            m = set(l for l in s.get_model() if l > 0)
            f = {e: a for e in E for a in (1, 2, 3) if var[(e, a)] in m}
            out.append(f)
            s.add_clause([-var[(e, f[e])] for e in E])
    return out


def comp_of(G, f, d, x):
    H = nx.Graph()
    H.add_nodes_from(G.nodes())
    H.add_edges_from(e for e, a in f.items() if a != d)
    return nx.node_connected_component(H, x)


def check_boundary(G, f, b):
    bd = {v: 0 for v in G.nodes()}
    for (u, v), a in f.items():
        assert a in (1, 2, 3)
        bd[u] ^= a
        bd[v] ^= a
    return all(bd[v] == b[v] for v in G.nodes())


def cyc4(G):
    """True iff no edge cut of size <= 3 leaves two components each containing a cycle."""
    E = list(G.edges())
    for k in (1, 2, 3):
        for cut in itertools.combinations(E, k):
            H = G.copy()
            H.remove_edges_from(cut)
            comps = list(nx.connected_components(H))
            cyclic = [C for C in comps if H.subgraph(C).number_of_edges() >= len(C)]
            if len(cyclic) >= 2:
                return False
    return True


def kc_missing(G, x, y):
    n = G.number_of_nodes()
    cover = set()
    nreal = 0
    for c in (1, 2, 3):
        b = {v: 0 for v in G.nodes()}
        b[x] = b[y] = c
        R = all_realizations(G, b)
        nreal += len(R)
        for f in R:
            assert check_boundary(G, f, b)
            for d in (1, 2, 3):
                if d != c:
                    cover |= comp_of(G, f, d, x)
    return sorted(set(range(n)) - cover), nreal


def three_support(G, x, y, z):
    n = G.number_of_nodes()
    b2 = {v: 0 for v in range(n)}; b2[x], b2[y], b2[z] = 1, 2, 3
    b4 = {v: 0 for v in range(n)}; b4[x], b4[y], b4[z] = 1, 1, 2
    # independent formulation (Lemma 3.4(iii)): G + w has a nowhere-zero Z2^2-flow
    Gw = G.copy(); w = n; Gw.add_edges_from([(w, x), (w, y), (w, z)])
    zero = {v: 0 for v in range(n + 1)}
    return (admissible(G, 'Z22', b2), admissible(G, 'Z22', b2, 'cadical153'),
            admissible(G, 'Z4', b4), admissible(Gw, 'Z22', zero))


def describe(G):
    return dict(n=G.number_of_nodes(), cubic=all(d == 3 for _, d in G.degree()),
                girth=nx.girth(G), edge_conn=nx.edge_connectivity(G),
                class2=not colourable(G))


if __name__ == '__main__':
    print('=== (6a) n=20, 3-edge-connected, girth 5 ===')
    G = load('S????A?O@_D?BAD@BOF??OW?Ao?M?CA_?')
    print(describe(G), 'cyc4:', cyc4(G))
    x, y = 2, 15
    print('G-2-15 colourable:', colourable(G, (x, y)), ' 2~15:', G.has_edge(x, y))
    miss, nr = kc_missing(G, x, y)
    print('realizations of c(1_x+1_y), all c:', nr, ' KC-missing z:', miss)
    for z in miss:
        print('  3-support', (x, y, z), '(Z22 minisat, Z22 cadical, Z4, G+w flow) =', three_support(G, x, y, z),
              ' G-x-z col:', colourable(G, (x, z)), ' G-y-z col:', colourable(G, (y, z)))

    print('=== (6b) n=28 snark, non-bicritical ===')
    G = load('[?_W@e?GG?G?_A??g?GCP?_O?KGG???G???A???Y??@???W?C?C???Bd????`??@')
    print(describe(G), 'cyc4:', cyc4(G))
    bad = [p for p in itertools.combinations(range(28), 2) if not colourable(G, p)]
    print('non-colourable pairs:', bad)
    x, y = 0, 2
    print('G-0-2 colourable:', colourable(G, (x, y)))
    miss, nr = kc_missing(G, x, y)
    print('realizations:', nr, ' KC-missing z:', miss)
    for z in miss:
        print('  3-support', (x, y, z), '=', three_support(G, x, y, z),
              ' G-x-z col:', colourable(G, (x, z)), ' G-y-z col:', colourable(G, (y, z)))

    print('=== (6c) GKC0 all-pairs failure, n=26 bicritical snark ===')
    G = load('Y?HI@eOGG??B_??@g???T?a??@k?????CO?????gO?????L@??O???E_')
    print(describe(G), 'cyc4:', cyc4(G))
    print('bicritical:', all(colourable(G, p) for p in itertools.combinations(range(26), 2)))
    c = 1
    b = {v: 0 for v in range(26)}; b[3] = b[9] = c
    R = all_realizations(G, b)
    sep = all(18 not in comp_of(G, f, c, 10) for f in R)
    print('realizations of 1*(1_3+1_9):', len(R), ' all separate 10 from 18 in H_1:', sep)
    bS = {v: 0 for v in range(26)}
    for v in (3, 9, 10, 18):
        bS[v] = c
    print('c*1_{3,9,10,18} admissible (Z22):', admissible(G, 'Z22', bS))
