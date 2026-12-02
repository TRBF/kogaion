"""V1 independent exact decision of almost-A-connectivity.

Method: subset-construction (determinised) transfer automaton directly over
boundary words b(v_1) b(v_2) ... b(v_n) in a fixed vertex order.  The
determinised state after a prefix is the set S of nowhere-zero assignments
to the current frontier edges (edges from processed to unprocessed vertices)
that extend to a nowhere-zero f on the processed part realising the prefix.
Edges are oriented from earlier to later vertex.  We count (with multiplicity
= number of prefixes) the words whose state becomes empty; at the end the
number of zero-sum words that died = number of non-admissible zero-sum b.

No use of the parity criterion (*) or Bad(G): this is a brute-force-in-
disguise exact computation of the image of the boundary map on nz f.
"""
import sys, itertools, random, json, time
import numpy as np
import networkx as nx

Z4, Z22 = 'Z4', 'Z22'


def add(A, x, y):
    return (x ^ y) if A == Z22 else (x + y) % 4


def neg(A, x):
    return x if A == Z22 else (-x) % 4


def best_order(G, tries=400, seed=1):
    rng = random.Random(seed)
    nodes = list(G.nodes())
    best = None
    for t in range(tries):
        start = rng.choice(nodes)
        order = [start]; done = {start}
        while len(order) < len(nodes):
            # greedy: pick vertex minimizing resulting frontier, tie random
            cands = set()
            for u in order:
                for w in G[u]:
                    if w not in done:
                        cands.add(w)
            if not cands:
                cands = set(nodes) - done
            def score(w):
                back = sum(1 for x in G[w] if x in done)
                return (3 - 2 * back, rng.random())
            w = min(cands, key=score)
            order.append(w); done.add(w)
        # compute max frontier
        pos = {v: i for i, v in enumerate(order)}
        mx = 0
        for k in range(len(order) + 1):
            f = sum(1 for (u, v) in G.edges() if (pos[u] < k) != (pos[v] < k))
            mx = max(mx, f)
        if best is None or mx < best[0]:
            best = (mx, order)
    return best


def count_nonadmissible(G, A, order=None, verbose=False):
    if order is None:
        order = best_order(G)[1]
    pos = {v: i for i, v in enumerate(order)}
    n = len(order)
    front = []  # list of edges (u,v) with pos[u]<pos[v], u processed
    # states: dict key=(sum, bytes) -> [array, count]
    init = np.ones((), dtype=bool)
    states = {(0, b''): [init, 1]}
    dead = [0, 0, 0, 0]
    maxstates = 0
    for k, v in enumerate(order):
        R = [i for i, e in enumerate(front) if e[1] == v]
        rest = [i for i in range(len(front)) if front[i][1] != v]
        N = [(v, w) for w in G[v] if pos[w] > k]
        # contribution of removed edges (entering v): -f
        rvals = list(itertools.product((1, 2, 3), repeat=len(R)))
        cvec = np.zeros(len(rvals), dtype=np.int64)
        for j, r in enumerate(rvals):
            c = 0
            for x in r:
                c = add(A, c, neg(A, x))
            cvec[j] = c
        cmask = [cvec == g for g in range(4)]
        svals = list(itertools.product((1, 2, 3), repeat=len(N)))
        dvec = []
        for s in svals:
            d = 0
            for x in s:
                d = add(A, d, x)
            dvec.append(d)
        idx = {}
        for a in range(4):
            # need c + d = a  -> c = a - d
            idx[a] = np.array([add(A, a, neg(A, d)) for d in dvec], dtype=np.int64)
        newfront = [front[i] for i in rest] + N
        newshape = (3,) * len(newfront)
        nd = [0, 0, 0, 0]
        for a in range(4):
            for s in range(4):
                nd[add(A, s, a)] += dead[s]
        dead = nd
        newstates = {}
        Mrest = 3 ** len(rest)
        for (sm, _), (S, cnt) in states.items():
            S2 = np.transpose(S, rest + R).reshape(Mrest, 3 ** len(R)) if len(front) else S.reshape(1, 1)
            M = np.zeros((Mrest, 4), dtype=bool)
            for g in range(4):
                if cmask[g].any():
                    M[:, g] = S2[:, cmask[g]].any(axis=1)
            for a in range(4):
                T = M[:, idx[a]].reshape(newshape)
                nsm = add(A, sm, a)
                if not T.any():
                    dead[nsm] += cnt
                    continue
                key = (nsm, np.packbits(T).tobytes())
                if key in newstates:
                    newstates[key][1] += cnt
                else:
                    newstates[key] = [T, cnt]
        states = newstates
        front = newfront
        maxstates = max(maxstates, len(states))
        if verbose:
            print(f'  step {k} |front|={len(front)} states={len(states)}', flush=True)
    accepted = sum(c for (_, c) in states.values())
    total = 4 ** n
    assert accepted + sum(dead) == total, (accepted, dead, total)
    zero_sum_words = 4 ** (n - 1)
    return dict(nonadm_zero_sum=dead[0], accepted=accepted,
                zero_sum_words=zero_sum_words, maxstates=maxstates)


if __name__ == '__main__':
    path = sys.argv[1]
    sel = None
    if len(sys.argv) > 2:
        sel = set(int(x) for x in sys.argv[2].split(','))
    with open(path, 'rb') as fh:
        lines = [l.strip() for l in fh if l.strip()]
    for i, line in enumerate(lines):
        if sel is not None and i not in sel:
            continue
        G = nx.from_graph6_bytes(line)
        t0 = time.time()
        w, order = best_order(G)
        out = {'idx': i, 'g6': line.decode(), 'width': w}
        for A in (Z22, Z4):
            r = count_nonadmissible(G, A, order)
            out[A] = r
        out['time'] = round(time.time() - t0, 2)
        print(json.dumps(out), flush=True)
