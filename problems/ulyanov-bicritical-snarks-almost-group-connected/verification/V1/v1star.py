"""Count non-admissible boundaries via criterion (*) (claims L0.8), with my own
Bad(G) (v1cover) and own enumeration of H in H_T = H0 + cycle space; compare
with the direct automaton counts (v1dfa3).  Purpose: validate (*) and the
reduction to Bad(G) on graphs where non-admissible b != 0 exist."""
import sys, json
import numpy as np
import networkx as nx
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import v1cover


def tjoin(G, n, E, T):
    """H0 subset of E with odd(H0) = T (spanning-tree leaf peeling)."""
    Tr = nx.minimum_spanning_tree(G)
    eid = {}
    for i, (u, v) in enumerate(E):
        eid[(u, v)] = i; eid[(v, u)] = i
    R = set(v for v in range(n) if (T >> v) & 1)
    deg = {v: Tr.degree(v) for v in Tr}
    Trc = Tr.copy(); H0 = set()
    leaves = [v for v in Trc if Trc.degree(v) == 1]
    while Trc.number_of_nodes() > 1:
        l = next(v for v in Trc if Trc.degree(v) == 1)
        p = next(iter(Trc[l]))
        if l in R:
            H0.add(eid[(l, p)]); R ^= {l, p}
        Trc.remove_node(l)
    assert not R
    return H0, Tr


def count_star(G, eps):
    G = nx.convert_node_labels_to_integers(G)
    n = G.number_of_nodes(); E = list(G.edges())
    r = v1cover.run(G, max_trees=30000, cap=10 ** 7)
    assert r['complete_witnessed'] or r['covered'] + r['solved_by_cpsat'] + r['bad_nonempty'] == r['target']
    Bad = [0] + r['bad_all']
    beta = np.arange(1 << n, dtype=np.int64)
    pc = np.bitwise_count(beta.astype(np.uint64)).astype(np.int64)
    total = 0
    for T in Bad:
        H0, Tr = tjoin(G, n, E, T)
        treeE = set(i for i, (u, v) in enumerate(E) if Tr.has_edge(u, v))
        cyc = []
        for i, (u, v) in enumerate(E):
            if i in treeE: continue
            path = nx.shortest_path(Tr, u, v)
            c = {i}
            for a, b in zip(path, path[1:]):
                c ^= {next(j for j, e in enumerate(E) if set(e) == {a, b})}
            cyc.append(c)
        parts = set()
        for mask in range(1 << len(cyc)):
            H = set(H0)
            for j in range(len(cyc)):
                if (mask >> j) & 1: H ^= cyc[j]
            Hg = nx.Graph(); Hg.add_nodes_from(range(n)); Hg.add_edges_from(E[i] for i in H)
            parts.add(frozenset(sum(1 << v for v in C) for C in nx.connected_components(Hg)))
        tsz = bin(T).count('1')
        # zero-sum: Z22: |beta| even ; Z4: |T| + 2|beta| = 0 mod 4
        zs = (pc % 2 == 0) if eps == 0 else (((tsz + 2 * pc) % 4) == 0)
        covered = np.zeros(1 << n, dtype=bool)
        for p in parts:
            ok = np.ones(1 << n, dtype=bool)
            for K in p:
                need = (bin(K).count('1') - eps * (bin(K & T).count('1') // 2)) % 2
                ok &= ((np.bitwise_count((beta & K).astype(np.uint64)) & 1) == need)
            covered |= ok
        total += int((zs & ~covered).sum())
    return total, len(Bad)


if __name__ == '__main__':
    path = sys.argv[1]; sel = [int(x) for x in sys.argv[2].split(',')]
    lines = [l.strip() for l in open(path, 'rb') if l.strip()]
    for i in sel:
        G = nx.from_graph6_bytes(lines[i])
        z22, nb = count_star(G, 0); z4, _ = count_star(G, 1)
        print(json.dumps(dict(idx=i, g6=lines[i].decode(), Bad_size=nb, star_Z22=z22, star_Z4=z4)), flush=True)
