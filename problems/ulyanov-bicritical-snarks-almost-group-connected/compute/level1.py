r"""Level 1 (scalable): compute Bad(G) exactly by
  (a) covering: for random spanning trees Tr, every T in X_Tr + W(cotree) is Good
      (H = Tr u Y, Y a cotree-subset with odd(Y) = T + X_Tr; such Y exists iff
       T + X_Tr is even on every component of (V, E - Tr)).  This is exact:
       Good = union over all spanning trees of these affine subspaces.
  (b) every even T not covered after sampling is decided exactly by the NFA (stage1.is_good).
T is stored as a bitmask on vertices 0..n-2 (vertex n-1 is determined by |T| even).
"""
import random
import sys
import time
import numpy as np
import networkx as nx
from common import good_order
from stage1 import make_step_fn, is_good


class DSU:
    def __init__(self, n):
        self.p = list(range(n))

    def f(self, x):
        while self.p[x] != x:
            self.p[x] = self.p[self.p[x]]
            x = self.p[x]
        return x

    def u(self, a, b):
        a, b = self.f(a), self.f(b)
        if a == b:
            return False
        self.p[a] = b
        return True


def random_tree(n, edges, rng):
    es = edges[:]
    rng.shuffle(es)
    d = DSU(n)
    tree, co = [], []
    for e in es:
        (tree if d.u(*e) else co).append(e)
    return tree, co


def random_dfs_tree(n, adj, rng):
    """Random depth-first-search tree (few leaves -> small odd set)."""
    start = rng.randrange(n)
    seen = [False] * n
    seen[start] = True
    stack = [(start, iter(rng.sample(adj[start], len(adj[start]))))]
    tree = []
    while stack:
        v, it = stack[-1]
        nxt = None
        for u in it:
            if not seen[u]:
                nxt = u
                break
        if nxt is None:
            stack.pop()
            continue
        seen[nxt] = True
        tree.append((v, nxt))
        stack.append((nxt, iter(rng.sample(adj[nxt], len(adj[nxt])))))
    ts = set(frozenset(e) for e in tree)
    return tree, ts


def subspace_elements(x0, basis):
    arr = np.array([x0], dtype=np.int64)
    for g in basis:
        arr = np.concatenate([arr, arr ^ np.int64(g)])
    return arr


def compute_bad_cover(G, n_trees=None, rng_seed=0, verbose=False, stall=4):
    n = G.number_of_nodes()
    edges = [tuple(e) for e in G.edges()]
    adjl = {v: list(G[v]) for v in G.nodes()}
    rng = random.Random(rng_seed)
    N = 1 << (n - 1)
    mask = N - 1
    marked = np.zeros(N, dtype=np.bool_)
    # odd-size subsets of 0..n-2 correspond to T containing vertex n-1; all indices valid
    rounds = 0
    prev_unmarked = None
    stall_count = 0
    t0 = time.time()
    while True:
        for it in range(2000):
            if it % 2 == 0:
                tree, co = random_tree(n, edges, rng)
            else:
                tree, ts = random_dfs_tree(n, adjl, rng)
                co = [e for e in edges if frozenset(e) not in ts]
            deg = [0] * n
            for a, b in tree:
                deg[a] += 1
                deg[b] += 1
            X = 0
            for v in range(n):
                if deg[v] % 2:
                    X |= 1 << v
            d = DSU(n)
            basis = []
            for a, b in co:
                if d.u(a, b):
                    basis.append((1 << a) | (1 << b))
            els = subspace_elements(X, basis) & mask
            marked[els] = True
        rounds += 1
        unmarked = N - int(np.count_nonzero(marked))
        if verbose:
            print(f'   round {rounds}: unmarked {unmarked}  ({time.time() - t0:.1f}s)', file=sys.stderr, flush=True)
        if prev_unmarked is not None and unmarked >= prev_unmarked * 0.98:
            stall_count += 1
        else:
            stall_count = 0
        prev_unmarked = unmarked
        if unmarked == 0 or stall_count >= stall or (n_trees and rounds * 2000 >= n_trees):
            break
    cand = np.nonzero(~marked)[0]
    del marked
    order, _ = good_order(G)
    steps = make_step_fn(G, order)
    cache = {}
    bad = []
    for idx in cand:
        idx = int(idx)
        T = set(v for v in range(n - 1) if idx >> v & 1)
        if len(T) % 2:
            T.add(n - 1)
        if not is_good(steps, order, T, cache):
            bad.append(frozenset(T))
    return bad, len(cand), rounds


if __name__ == '__main__':
    from common import read_g6
    from collections import Counter
    for g6, G in read_g6(sys.argv[1]):
        G = nx.convert_node_labels_to_integers(G)
        t = time.time()
        bad, nc, rounds = compute_bad_cover(G, verbose='-v' in sys.argv)
        print(g6, 'n_bad', len(bad), 'uncovered_candidates', nc, 'sizes', sorted(Counter(len(T) for T in bad).items()),
              'time %.1f' % (time.time() - t), flush=True)
