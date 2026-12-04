"""For each cubic graph and each even T, compute:
  bad(T)      : no connected spanning H with odd(H)=T
  cov2(T)     : every Z (|Z| even) has some H, odd(H)=T, all comps |K∩Z| even      (Z2^2, X=T)
  cov4(T)     : every Z (|Z| = |T|/2 mod 2) has some H, all comps |K∩Z| = |K∩T|/2   (Z4)
(T=∅ excludes Z=V, i.e. b=0.)
Reports T with bad & cov2, and T with cov2 != cov4.
Usage: python local_cover.py < graphs.g6
"""
import sys
import numpy as np
import networkx as nx

def comps_of(n, adjmasks_edges, H):
    # H: list of edges (u,v); returns tuple of component bitmasks
    parent = list(range(n))
    def f(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]; x = parent[x]
        return x
    for u, v in H:
        a, b = f(u), f(v)
        if a != b: parent[a] = b
    d = {}
    for x in range(n):
        r = f(x); d[r] = d.get(r, 0) | (1 << x)
    return tuple(sorted(d.values()))

def analyse(G):
    n = G.number_of_nodes()
    E = list(G.edges())
    m = len(E)
    # cycle space basis + T-join particular solutions via enumeration of all subsets (small n)
    byT = {}
    # enumerate via gray code for odd set; components recomputed
    for s in range(1 << m):
        H = [E[i] for i in range(m) if s >> i & 1]
        odd = 0
        for u, v in H:
            odd ^= (1 << u) ^ (1 << v)
        p = comps_of(n, None, H)
        byT.setdefault(odd, set()).add(p)
    N = 1 << n
    Zs = np.arange(N, dtype=np.int64)
    par = np.array([bin(z).count('1') & 1 for z in range(N)], dtype=np.int8)
    out = []
    for T, parts in byT.items():
        tsz = bin(T).count('1')
        bad = not any(len(p) == 1 for p in parts)
        if not bad:
            out.append((T, False, True, True)); continue
        # keep maximal (coarsest) partitions
        parts = list(parts)
        def coarser(q, p):  # q coarser-or-equal than p
            return all(any(K & Kq == K for Kq in q) for K in p)
        maxi = [p for p in parts if not any(q != p and coarser(q, p) for q in parts)]
        cov2 = np.zeros(N, dtype=bool); cov4 = np.zeros(N, dtype=bool)
        for p in maxi:
            ok2 = np.ones(N, dtype=bool); ok4 = np.ones(N, dtype=bool)
            for K in p:
                pk = par[Zs & K]
                ok2 &= (pk == 0)
                ok4 &= (pk == ((bin(K & T).count('1') // 2) & 1))
            cov2 |= ok2; cov4 |= ok4
        need2 = par == 0
        need4 = par == ((tsz // 2) & 1)
        if T == 0:
            need2[N - 1] = False; need4[N - 1] = False
        c2 = bool(np.all(cov2[need2])); c4 = bool(np.all(cov4[need4]))
        out.append((T, True, c2, c4, int((need2 & ~cov2).sum()), int((need4 & ~cov4).sum())))
    return out

def main():
    idx = 0
    for line in sys.stdin:
        line = line.strip()
        if not line: continue
        G = nx.from_graph6_bytes(line.encode())
        G = nx.convert_node_labels_to_integers(G)
        res = analyse(G)
        badcov = [r for r in res if r[1] and r[2] and r[0] != 0]
        diff = [r for r in res if r[2] != r[3]]
        nbad = sum(1 for r in res if r[1] and r[0] != 0)
        tot2 = sum(r[4] for r in res if r[1]); tot4 = sum(r[5] for r in res if r[1])
        print(idx, line, 'n=%d nonemptyBad=%d badButCov2=%d cov2!=cov4=%d uncov2=%d uncov4=%d'
              % (G.number_of_nodes(), nbad, len(badcov), len(diff), tot2, tot4), flush=True)
        for r in badcov[:5]:
            print('   badButCov2 T=', bin(r[0]), 'cov4=', r[3])
        for r in diff[:5]:
            print('   diff T=', bin(r[0]), r[1:])
        idx += 1

if __name__ == '__main__':
    main()
