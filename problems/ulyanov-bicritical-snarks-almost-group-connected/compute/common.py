"""Common utilities: graph6 IO, groups, vertex orderings.

Groups are encoded on {0,1,2,3}:
  Z22: element i <-> bit pair, addition = XOR, negation = identity.
  Z4 : element i <-> i mod 4, addition mod 4, negation = -i mod 4.
Edges are oriented from the endpoint earlier in the chosen vertex order to the later one
(admissibility does not depend on orientation: negate f on reversed edges).
"""
import random
import networkx as nx


def read_g6(path):
    gs = []
    with open(path, 'rb') as fh:
        for line in fh:
            line = line.strip()
            if not line or line.startswith(b'>>'):
                continue
            gs.append((line.decode(), nx.from_graph6_bytes(line)))
    return gs


def add(group, a, b):
    return (a ^ b) if group == 'Z22' else (a + b) % 4


def neg(group, a):
    return a if group == 'Z22' else (-a) % 4


def cut_profile(G, order):
    pos = {v: i for i, v in enumerate(order)}
    width = 0
    cur = 0
    for i, v in enumerate(order):
        back = sum(1 for u in G[v] if pos[u] < i)
        fwd = G.degree(v) - back
        cur += fwd - back
        width = max(width, cur)
    return width


def good_order(G, tries=200, seed=1):
    """Heuristic linear layout minimising the maximum number of edges crossing a cut
    (frontier size); the DP state space is 3^frontier."""
    rng = random.Random(seed)
    nodes = list(G.nodes())
    best, bestw = None, 10 ** 9
    for t in range(tries):
        start = nodes[t % len(nodes)] if t < len(nodes) else rng.choice(nodes)
        order = [start]
        done = {start}
        while len(order) < len(nodes):
            cands = []
            for v in nodes:
                if v in done:
                    continue
                back = sum(1 for u in G[v] if u in done)
                if back == 0:
                    continue
                cands.append((-(2 * back - G.degree(v)), rng.random(), v))
            if not cands:
                v = rng.choice([x for x in nodes if x not in done])
            else:
                cands.sort()
                # some randomisation among the best
                topk = [c for c in cands if c[0] == cands[0][0]]
                v = rng.choice(topk)[2]
            order.append(v)
            done.add(v)
        w = cut_profile(G, order)
        if w < bestw:
            best, bestw = order, w
    return best, bestw
