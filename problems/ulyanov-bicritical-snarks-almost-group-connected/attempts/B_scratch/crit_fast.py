"""Fast criterion: for every H subset E, record (T, partition, rhs) and mark admissible beta
with numpy bit tricks.  Returns for each group the set of non-admissible zero-sum b as
(Tmask, betamask) pairs."""
import sys
import numpy as np
import networkx as nx

POP = np.array([bin(i).count('1') & 1 for i in range(1 << 16)], dtype=np.uint8)


def par(x):  # parity of popcount for uint32 arrays
    return (POP[x & 0xFFFF] ^ POP[(x >> 16) & 0xFFFF])


def analyse(G):
    G = nx.convert_node_labels_to_integers(G)
    n = G.number_of_nodes(); E = list(G.edges()); m = len(E)
    allb = np.arange(1 << n, dtype=np.uint32)
    adm = {'Z4': {}, 'Z22': {}}
    seen = set()
    # Gray-code-free simple loop
    for mask in range(1 << m):
        p = list(range(n))
        def fd(x):
            while p[x] != x:
                p[x] = p[p[x]]; x = p[x]
            return x
        T = 0
        for i in range(m):
            if mask >> i & 1:
                u, v = E[i]
                T ^= (1 << u) ^ (1 << v)
                a, b = fd(u), fd(v)
                if a != b: p[a] = b
        Ks = {}
        for v in range(n): Ks.setdefault(fd(v), 0); Ks[fd(v)] |= 1 << v
        Ks = tuple(sorted(Ks.values()))
        key = (T, Ks)
        if key in seen: continue
        seen.add(key)
        for grp, eps in (('Z4', 1), ('Z22', 0)):
            ok = np.ones(1 << n, dtype=bool)
            for K in Ks:
                r = (bin(K).count('1') - eps * (bin(K & T).count('1') // 2)) & 1
                ok &= (par(allb & np.uint32(K)) == r)
            cur = adm[grp].get(T)
            adm[grp][T] = ok if cur is None else (cur | ok)
    res = {}
    for grp in ('Z4', 'Z22'):
        non = []
        for T in range(1 << n):
            if bin(T).count('1') % 2: continue
            need = (bin(T).count('1') // 2) & 1 if grp == 'Z4' else 0
            zs = (par(allb) == need)
            a = adm[grp].get(T, np.zeros(1 << n, dtype=bool))
            bad = np.nonzero(zs & ~a)[0]
            non += [(T, int(x)) for x in bad]
        res[grp] = non
    return res


if __name__ == '__main__':
    import random
    gs = [('petersen', nx.petersen_graph())]
    # cubic graphs with bridges / 2-cuts on 10 vertices
    for s in range(40):
        G = nx.random_regular_graph(3, 10, seed=s)
        gs.append(('r10_%d' % s, G))
    # bridge graph: two K4-with-subdivided-edge joined by a bridge (n=10)
    B = nx.Graph()
    def blob(o):
        # K4 on o..o+3 with edge (o,o+1) subdivided by o+4
        es = [(o, o+2), (o, o+3), (o+1, o+2), (o+1, o+3), (o+2, o+3), (o, o+4), (o+1, o+4)]
        return es
    B.add_edges_from(blob(0) + blob(5) + [(4, 9)])
    gs.append(('bridge10', B))
    for name, G in gs:
        if not nx.is_connected(G): continue
        r = analyse(G)
        ec = nx.edge_connectivity(G)
        s4 = set(r['Z4']); s2 = set(r['Z22'])
        print(name, 'ec', ec, 'nonadm Z4', len(s4), 'Z22', len(s2),
              'sameT-multiset', sorted(T for T, _ in s4) == sorted(T for T, _ in s2), flush=True)
