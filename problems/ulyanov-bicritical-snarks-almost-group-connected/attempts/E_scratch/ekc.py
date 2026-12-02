"""Solver E: test the Even-Kempe-Cycle conjecture EKC(x,y,T') and its special cases.
Z2^2 encoded as {1,2,3} with xor.
For a pair x,y: R = realizations f0 of 1*(1_x+1_y) (all, up to limit).  For d in {2,3}, the components of
H_d(f0) = {e : f0(e) != d}; C0 = component of x (contains y).  'Cycle components' = the others.
EKC(x,y,T'): exists (f0,d) such that every component other than C0 meets T' evenly.
Special cases: T'={z} is KC; T'={z,w} is KC2; T'=V-{x,y} is 'all closed Kempe chains even'.
Usage: ekc.py file.g6 index nsamples seed [limit]
"""
import sys, random, itertools
import networkx as nx

def setup(G):
    n = G.number_of_nodes(); adj = [list(G[v]) for v in range(n)]
    E = [tuple(sorted(e)) for e in G.edges()]; eidx = {e: i for i, e in enumerate(E)}
    inc = [[eidx[tuple(sorted((v, u)))] for u in adj[v]] for v in range(n)]
    order = []; seen = set()
    for e in nx.edge_bfs(G, 0):
        i = eidx[tuple(sorted(e[:2]))]
        if i not in seen: seen.add(i); order.append(i)
    last = {}
    for p, i in enumerate(order):
        for v in E[i]: last[v] = p
    closing = [[] for _ in order]
    for v, p in last.items(): closing[p].append(v)
    return n, adj, E, eidx, inc, order, closing

def realizations(S, b, limit):
    n, adj, E, eidx, inc, order, closing = S
    f = [0] * len(E); out = []
    def rec(p):
        if len(out) >= limit: return
        if p == len(order): out.append(f[:]); return
        i = order[p]
        for c in (1, 2, 3):
            f[i] = c; ok = True
            for v in closing[p]:
                s = 0
                for j in inc[v]: s ^= f[j]
                if s != b[v]: ok = False; break
            if ok: rec(p + 1)
        f[i] = 0
    rec(0)
    return out

def components(S, f, d):
    n, adj, E, eidx, inc, order, closing = S
    lab = [-1] * n; comps = []
    for s in range(n):
        if lab[s] >= 0: continue
        m = 0; st = [s]; lab[s] = len(comps)
        while st:
            a = st.pop(); m |= 1 << a
            for u in adj[a]:
                if lab[u] < 0 and f[eidx[(min(a, u), max(a, u))]] != d:
                    lab[u] = len(comps); st.append(u)
        comps.append(m)
    return comps, lab

def pair_data(S, x, y, limit):
    n = S[0]
    b = [0] * n; b[x] = 1; b[y] = 1
    R = realizations(S, b, limit)
    data = []
    for f in R:
        for d in (2, 3):
            comps, lab = components(S, f, d)
            cyc = [m for i, m in enumerate(comps) if i != lab[x]]
            data.append(cyc)
    return R, data

def ekc(data, Tmask):
    for cyc in data:
        if all(bin(m & Tmask).count('1') % 2 == 0 for m in cyc):
            return True
    return False

def main():
    path, gi, ns, seed = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
    limit = int(sys.argv[5]) if len(sys.argv) > 5 else 100000
    lines = [l.strip() for l in open(path, 'rb') if l.strip()]
    G = nx.convert_node_labels_to_integers(nx.from_graph6_bytes(lines[gi]))
    S = setup(G); n = S[0]
    rnd = random.Random(seed)
    stats = {'KC': [0, 0], 'KC2': [0, 0], 'ALL': [0, 0], 'rand': [0, 0]}
    fails = []
    pairs = list(itertools.combinations(range(n), 2))
    if ns < len(pairs): pairs = rnd.sample(pairs, ns)
    for x, y in pairs:
        R, data = pair_data(S, x, y, limit)
        full = len(R) < limit
        rest = [v for v in range(n) if v not in (x, y)]
        tests = [('KC', 1 << z) for z in rest]
        tests += [('KC2', (1 << z) | (1 << w)) for z, w in itertools.combinations(rest, 2)]
        tests.append(('ALL', sum(1 << v for v in rest)))
        for _ in range(60):
            k = rnd.randint(3, len(rest)); Tm = sum(1 << v for v in rnd.sample(rest, k))
            tests.append(('rand', Tm))
        for kind, Tm in tests:
            ok = ekc(data, Tm)
            stats[kind][0] += 1
            if not ok:
                stats[kind][1] += 1
                if len(fails) < 8: fails.append((kind, x, y, [v for v in range(n) if Tm >> v & 1], len(R), full))
    print('graph', gi, 'n', n, 'pairs', len(pairs), {k: tuple(v) for k, v in stats.items()}, flush=True)
    for fl in fails: print('  FAIL', fl, flush=True)

if __name__ == '__main__':
    main()
