"""Critic: test Conjecture KC (solver C) exactly as stated:
for every pair {x,y} (G-x-y colourable) and every z not in {x,y}, there is a realization f0 of
c(1_x+1_y) and d != c with z in K_d(f0) (component of x in the subgraph of edges with f0 != d).
Equivalently: union over all realizations f0 and both d of K_d(f0) = V.
Realizations = colourings of G-x-y, extended (both orders at a common neighbour of x,y).
Enumerates colourings lazily, stops per pair once cover is full.
Usage: kc_test.py file.g6 [indices...]"""
import sys, itertools
import networkx as nx

def run(G):
    n = G.number_of_nodes()
    adj = {v: list(G[v]) for v in G}
    bad_pairs = []
    min_cover = n
    for x, y in itertools.combinations(range(n), 2):
        rem = {x, y}
        H = G.subgraph([v for v in G if v not in rem])
        order = []
        seen = set()
        for e in nx.edge_bfs(H):
            t = tuple(sorted(e[:2]))
            if t not in seen:
                seen.add(t); order.append(t)
        for e in H.edges():
            t = tuple(sorted(e))
            if t not in seen:
                seen.add(t); order.append(t)
        used = {v: 0 for v in G}
        col = {}
        cover = {x, y}
        state = {'done': False, 'ncol': 0}

        def comp_x(f, cols):
            s = {x}; st = [x]
            while st:
                a = st.pop()
                for u in adj[a]:
                    if u not in s and f[(min(a, u), max(a, u))] in cols:
                        s.add(u); st.append(u)
            return s

        def process():
            state['ncol'] += 1
            # extensions
            fixed = dict(col)
            choices = []  # list of (w, [edges to x/y], missing colours)
            for w in G:
                if w in rem: continue
                nb = [u for u in adj[w] if u in rem]
                if not nb: continue
                miss = [c for c in range(3) if not (used[w] >> c) & 1]
                assert len(miss) == len(nb)
                es = [(min(w, u), max(w, u)) for u in nb]
                if len(es) == 1:
                    fixed[es[0]] = miss[0]
                else:
                    choices.append((es, miss))
            xy = (min(x, y), max(x, y))
            for perm in itertools.product([0, 1], repeat=len(choices)):
                f = dict(fixed)
                for (es, miss), p in zip(choices, perm):
                    f[es[0]] = miss[p]; f[es[1]] = miss[1 - p]
                if G.has_edge(x, y):
                    others = [f[(min(x, u), max(x, u))] for u in adj[x] if u != y]
                    if others[0] != others[1]:
                        raise RuntimeError('class-2 violated?')
                    # defect colour c: xy must be c; any c works (sigma symmetry) -- take all three
                    cand = []
                    for c in range(3):
                        g = dict(f); g[xy] = c; cand.append((g, c))
                else:
                    cnt = [0, 0, 0]
                    for u in adj[x]: cnt[f[(min(x, u), max(x, u))]] += 1
                    odd = [i for i in range(3) if cnt[i] % 2]
                    if len(odd) != 1:
                        raise RuntimeError("x rainbow")
                    cand = [(f, odd[0])]
                for g, p in cand:
                    # check boundary at x,y is p (sanity)
                    for t in range(3):
                        if t == p: continue
                        cover.update(comp_x(g, {p, t}))
            if len(cover) == n:
                state['done'] = True

        def rec(i):
            if state['done']: return
            if i == len(order):
                process(); return
            u, v = order[i]
            for c in range(3):
                if i == 0 and c != 0: continue
                if (used[u] >> c) & 1 or (used[v] >> c) & 1: continue
                col[(u, v)] = c; used[u] |= 1 << c; used[v] |= 1 << c
                rec(i + 1)
                used[u] &= ~(1 << c); used[v] &= ~(1 << c); del col[(u, v)]
                if state['done']: return
        rec(0)
        if len(cover) < n:
            bad_pairs.append(((x, y), sorted(set(range(n)) - cover), state['ncol']))
        min_cover = min(min_cover, len(cover))
    return bad_pairs, min_cover

if __name__ == '__main__':
    path = sys.argv[1]
    lines = [l.strip() for l in open(path, 'rb') if l.strip()]
    idx = list(map(int, sys.argv[2:])) or range(len(lines))
    for i in idx:
        G = nx.convert_node_labels_to_integers(nx.from_graph6_bytes(lines[i]))
        bad, mc = run(G)
        print(i, G.number_of_nodes(), 'pairs with incomplete KC cover:', len(bad), 'min cover', mc, bad[:5], flush=True)
