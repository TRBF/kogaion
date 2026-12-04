"""Per bad T: uncovered Z counts for Z2^2 (X=T, |K∩Z| even) and Z4 (|K∩Z| = |K∩T|/2).
Reads compute/results/snarks_N.jsonl (Bad lists); only non-bicritical graphs have nonempty Bad.
Usage: python perT.py N [maxgraphs]
"""
import sys, json
import numpy as np
import networkx as nx

ROOT = '/Users/charlesdelort/kogaion/problems/ulyanov-bicritical-snarks-almost-group-connected/compute/results/'

def popc(a):
    return np.bitwise_count(a)

def partitions_for_T(G, E, Tset):
    n = G.number_of_nodes()
    # particular T-join via spanning tree
    Tr = nx.minimum_spanning_tree(G)
    # T-join in tree: edge in join iff subtree below has odd # T
    root = 0
    parent = {root: None}; order = [root]
    for u in order:
        for w in Tr[u]:
            if w not in parent:
                parent[w] = u; order.append(w)
    cnt = {v: (1 if v in Tset else 0) for v in G}
    H0 = set()
    for v in reversed(order[1:]):
        if cnt[v] % 2 == 1:
            H0.add(frozenset((v, parent[v])))
        cnt[parent[v]] += cnt[v]
    # cycle basis via fundamental cycles
    eidx = {frozenset(e): i for i, e in enumerate(E)}
    m = len(E)
    h0 = 0
    for e in H0: h0 |= 1 << eidx[e]
    treeE = {frozenset(e) for e in Tr.edges()}
    basis = []
    for e in E:
        fe = frozenset(e)
        if fe in treeE: continue
        u, v = e
        path = nx.shortest_path(Tr, u, v)
        c = 1 << eidx[fe]
        for a, b in zip(path, path[1:]):
            c ^= 1 << eidx[frozenset((a, b))]
        basis.append(c)
    parts = set()
    k = len(basis)
    cur = h0
    # gray code
    for i in range(1 << k):
        if i:
            j = (i & -i).bit_length() - 1
            cur ^= basis[j]
        par = list(range(n))
        def f(x):
            while par[x] != x:
                par[x] = par[par[x]]; x = par[x]
            return x
        s = cur
        while s:
            lb = s & -s; ii = lb.bit_length() - 1; s ^= lb
            u, v = E[ii]
            a, b = f(u), f(v)
            if a != b: par[a] = b
        d = {}
        for x in range(n):
            r = f(x); d[r] = d.get(r, 0) | (1 << x)
        parts.add(tuple(sorted(d.values())))
    return parts

def coarser(q, p):
    return all(any(K & Kq == K for Kq in q) for K in p)

def cover(n, T, parts):
    tsz = bin(T).count('1')
    parts = list(parts)
    if any(len(p) == 1 for p in parts):
        return 0, 0, True
    maxi = [p for p in parts if not any(q != p and coarser(q, p) for q in parts)]
    N = 1 << n
    Zs = np.arange(N, dtype=np.uint32)
    pz = (popc(Zs) & 1).astype(np.uint8)
    cov2 = np.zeros(N, dtype=bool); cov4 = np.zeros(N, dtype=bool)
    for p in maxi:
        ok2 = np.ones(N, dtype=bool); ok4 = np.ones(N, dtype=bool)
        for K in p:
            pk = (popc(Zs & np.uint32(K)) & 1).astype(np.uint8)
            ok2 &= (pk == 0)
            ok4 &= (pk == ((bin(K & T).count('1') // 2) & 1))
        cov2 |= ok2; cov4 |= ok4
    need2 = pz == 0
    need4 = pz == ((tsz // 2) & 1)
    if T == 0:
        need2[N - 1] = False; need4[N - 1] = False
    u2 = int((need2 & ~cov2).sum()); u4 = int((need4 & ~cov4).sum())
    return u2, u4, False

def main():
    N = int(sys.argv[1]); maxg = int(sys.argv[2]) if len(sys.argv) > 2 else 10**9
    gi = 0
    for line in open(ROOT + 'snarks_%d.jsonl' % N):
        r = json.loads(line)
        if r.get('bicritical'): continue
        if gi >= maxg: break
        G = nx.from_graph6_bytes(r['g6'].encode())
        n = G.number_of_nodes(); E = list(G.edges())
        tot2 = tot4 = 0
        rows = []
        for Tl in r['Bad']:
            T = sum(1 << v for v in Tl)
            parts = partitions_for_T(G, E, set(Tl))
            u2, u4, good = cover(n, T, parts)
            assert not good, ('Bad T is good?', Tl)
            tot2 += u2; tot4 += u4
            rows.append((Tl, u2, u4))
        z22 = r.get('Z22', {}).get('n_nonadmissible'); z4 = r.get('Z4', {}).get('n_nonadmissible')
        print('graph', gi, r['g6'], 'Bad', len(r['Bad']), 'sum uncov2', tot2, 'sum uncov4', tot4, 'reported', z22, z4, flush=True)
        for Tl, u2, u4 in rows:
            flag = '' if (u2 > 0) == (u4 > 0) else '  <-- one covered, other not'
            if u2 != u4 or flag:
                print('   T', Tl, 'uncov2', u2, 'uncov4', u4, flag)
        gi += 1

if __name__ == '__main__':
    main()
