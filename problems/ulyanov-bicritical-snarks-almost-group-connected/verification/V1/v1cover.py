"""V1 witness-based check of Bad(G) = {emptyset}.

Every connected spanning H contains a spanning tree Tr, and H = Tr u X with
X a subset of the cotree; odd(H) = odd(Tr) xor odd(X).  For random spanning
trees we mark all 2^(m-n+1) such odd-sets in a bitmap over 2^n.  If every
nonempty even T gets marked, every such T is odd(H) for an explicit connected
spanning H, i.e. Bad(G) = {emptyset}.  Leftovers are attacked by trees that
are forced to contain chosen edges (random weights biased), then reported.
"""
import sys, random, json, time
import numpy as np
import networkx as nx


def run(G, max_trees=200000, seed=0, report_every=2000, cap=20000):
    rng = random.Random(seed)
    G = nx.convert_node_labels_to_integers(G)
    n = G.number_of_nodes()
    E = list(G.edges())
    emask = np.array([(1 << u) | (1 << v) for u, v in E], dtype=np.int64)
    seen = np.zeros(1 << n, dtype=bool)
    # odd(H) is always an even set, so marks only land on even sets
    target = (1 << (n - 1)) - 1
    covered = 0
    trees = 0
    uncovered_list = None
    t0 = time.time()
    while trees < max_trees:
        if uncovered_list is not None and len(uncovered_list) > 0:
            # focus: pick an uncovered T and weight edges so that tree is random
            pass
        if trees % 2 == 1:
            # random DFS tree (path-like, few leaves)
            start = rng.randrange(n); vis = {start}; stack = [start]; tree_e = []
            eid = {}
            for k, (u, v) in enumerate(E):
                eid[(u, v)] = k; eid[(v, u)] = k
            while stack:
                x = stack[-1]
                nbrs = [y for y in G[x] if y not in vis]
                if not nbrs:
                    stack.pop(); continue
                y = rng.choice(nbrs); vis.add(y); tree_e.append(eid[(x, y)]); stack.append(y)
            ts = set(tree_e)
            w = {e: (0.0 if e in ts else 1.0 + rng.random()) for e in range(len(E))}
        else:
            w = {e: rng.random() for e in range(len(E))}
        # Kruskal
        parent = list(range(n))
        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]; x = parent[x]
            return x
        tree, cot = [], []
        for e in sorted(range(len(E)), key=lambda e: w[e]):
            u, v = E[e]
            ru, rv = find(u), find(v)
            if ru != rv:
                parent[ru] = rv; tree.append(e)
            else:
                cot.append(e)
        base = 0
        for e in tree:
            base ^= int(emask[e])
        arr = np.array([base], dtype=np.int64)
        for e in cot:
            arr = np.concatenate([arr, arr ^ emask[e]])
        seen[arr] = True
        trees += 1
        if trees % report_every == 0:
            covered = int(seen.sum()) - int(seen[0])
            if covered == target:
                break
    covered = int(seen.sum()) - int(seen[0])
    unc = []
    if covered < target:
        CH = 1 << 22
        for st in range(0, 1 << n, CH):
            idx = np.nonzero(~seen[st:st + CH])[0] + st
            par = np.bitwise_count(idx.astype(np.uint64)) & 1
            idx = idx[(par == 0) & (idx != 0)]
            unc.extend(int(x) for x in idx[:max(0, 5 - len(unc))])
            if len(unc) >= 5: break
    # exact per-T decision for leftovers (CP-SAT, connectivity by flow)
    solved = 0; badT = []
    if covered < target:
        allunc = []
        CH = 1 << 22
        for st in range(0, 1 << n, CH):
            idx = np.nonzero(~seen[st:st + CH])[0] + st
            par = np.bitwise_count(idx.astype(np.uint64)) & 1
            allunc.extend(int(x) for x in idx[(par == 0) & (idx != 0)])
            if len(allunc) > cap: break
        if len(allunc) <= cap:
            from v1cegar import PerT
            pt = PerT(G, E)
            for T in allunc:
                H = pt.solve(T)
                if H is None:
                    badT.append(T)
                else:
                    assert check_H(G, E, n, T, H)
                    solved += 1
    return dict(complete_witnessed=(covered + solved == target), n=n, trees=trees, solved_by_cpsat=solved, bad_nonempty=len(badT), bad_all=badT, bad_sample=badT[:5], trees_=trees, target=target, covered=covered,
                uncovered=target - covered, sample_uncovered=unc,
                time=round(time.time() - t0, 1))


def check_H(G, E, n, T, H):
    deg = [0] * n
    Hg = nx.Graph(); Hg.add_nodes_from(range(n))
    for e in H:
        u, v = E[e]; deg[u] += 1; deg[v] += 1; Hg.add_edge(u, v)
    odd = sum(1 << v for v in range(n) if deg[v] % 2)
    return odd == T and nx.is_connected(Hg)


def exact_H(G, E, n, T):
    from ortools.sat.python import cp_model
    m = cp_model.CpModel()
    x = [m.NewBoolVar(f'x{i}') for i in range(len(E))]
    for v in range(n):
        inc = [x[i] for i, (a, b) in enumerate(E) if v in (a, b)]
        k = m.NewIntVar(0, 2, f'k{v}')
        m.Add(sum(inc) == 2 * k + ((T >> v) & 1))
    fl = {}
    for i, (a, b) in enumerate(E):
        for (p, q) in ((a, b), (b, a)):
            fl[(p, q)] = m.NewIntVar(0, n - 1, f'f{p}_{q}')
            m.Add(fl[(p, q)] <= (n - 1) * x[i])
    for v in range(1, n):
        m.Add(sum(fl[(u, v)] for u in G[v]) - sum(fl[(v, u)] for u in G[v]) == 1)
    s = cp_model.CpSolver(); s.parameters.num_workers = 1
    r = s.Solve(m)
    if r in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        return [i for i in range(len(E)) if s.Value(x[i])]
    assert r == cp_model.INFEASIBLE, r
    return None


if __name__ == '__main__':
    path = sys.argv[1]
    sel = None if len(sys.argv) < 3 or sys.argv[2] == 'all' else set(int(x) for x in sys.argv[2].split(','))
    maxt = int(sys.argv[3]) if len(sys.argv) > 3 else 200000
    cap = int(sys.argv[4]) if len(sys.argv) > 4 else 20000
    lines = [l.strip() for l in open(path, 'rb') if l.strip()]
    for i, l in enumerate(lines):
        if sel is not None and i not in sel:
            continue
        G = nx.from_graph6_bytes(l)
        r = run(G, max_trees=maxt, cap=cap)
        r['idx'] = i; r['g6'] = l.decode()
        print(json.dumps(r), flush=True)
