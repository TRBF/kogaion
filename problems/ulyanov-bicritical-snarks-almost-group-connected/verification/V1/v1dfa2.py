"""V1 DFA, version 2: same determinised boundary automaton as v1dfa.py, plus
 - quotient by Aut(A) (sigma applied to all edge values maps realisations of b
   to realisations of sigma.b; zero-sum and b=0 are preserved), states stored
   in canonical form (lexicographically minimal packed bytes over Aut(A));
 - a word whose state dies after k letters with r = n-k letters left has
   exactly 4^(r-1) zero-sum completions if r>=1 (last letter fixes the sum),
   and is zero-sum itself iff its sum is 0 when r = 0.
Returns the exact number of non-admissible zero-sum boundaries."""
import sys, itertools, json, time
import numpy as np
import networkx as nx
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from v1dfa import best_order, add, neg, Z4, Z22

AUT = {Z22: [dict(zip((1, 2, 3), p)) for p in itertools.permutations((1, 2, 3))],
       Z4: [{1: 1, 2: 2, 3: 3}, {1: 3, 2: 2, 3: 1}]}


def perm_index(w, sig):
    """P with (sigma.S).flat[i] = S.flat[P[i]]; sigma.S(g) = S(sigma^-1 g)."""
    if w == 0:
        return np.zeros(1, dtype=np.int64)
    inv = np.zeros(3, dtype=np.int64)
    for a in (1, 2, 3):
        inv[sig[a] - 1] = a - 1
    grids = np.indices((3,) * w).reshape(w, -1)
    src = inv[grids]
    return np.ravel_multi_index(tuple(src), (3,) * w)


def count_nonadmissible(G, A, order=None, verbose=False, use_aut=True):
    if order is None:
        order = best_order(G)[1]
    pos = {v: i for i, v in enumerate(order)}
    n = len(order)
    front = []
    states = {b'\x80': 1}   # packed bits of a 0-dim True array (shape ())
    shape_of = ()
    nonadm = 0
    maxstates = 0
    auts = AUT[A] if use_aut else AUT[A][:1]
    for k, v in enumerate(order):
        R = [i for i, e in enumerate(front) if e[1] == v]
        rest = [i for i in range(len(front)) if front[i][1] != v]
        N = [(v, w) for w in G[v] if pos[w] > k]
        cvec = []
        for r in itertools.product((1, 2, 3), repeat=len(R)):
            c = 0
            for x in r:
                c = add(A, c, neg(A, x))
            cvec.append(c)
        cvec = np.array(cvec)
        cmask = [cvec == g for g in range(4)]
        dvec = []
        for s in itertools.product((1, 2, 3), repeat=len(N)):
            d = 0
            for x in s:
                d = add(A, d, x)
            dvec.append(d)
        idx = {a: np.array([add(A, a, neg(A, d)) for d in dvec], dtype=np.int64) for a in range(4)}
        newfront = [front[i] for i in rest] + N
        w2 = len(newfront)
        size_old = 3 ** len(front); size_new = 3 ** w2
        perms = [perm_index(w2, sg) for sg in auts]
        Mrest = 3 ** len(rest)
        remaining = n - k - 1
        newstates = {}
        oldshape = (3,) * len(front)
        for key, cnt in states.items():
            S = np.unpackbits(np.frombuffer(key, dtype=np.uint8), count=size_old).astype(bool).reshape(oldshape)
            S2 = np.transpose(S, rest + R).reshape(Mrest, 3 ** len(R)) if front else S.reshape(1, 1)
            M = np.zeros((Mrest, 4), dtype=bool)
            for g in range(4):
                if cmask[g].any():
                    M[:, g] = S2[:, cmask[g]].any(axis=1)
            for a in range(4):
                T = M[:, idx[a]].reshape(-1)
                if not T.any():
                    if remaining >= 1:
                        nonadm += cnt * 4 ** (remaining - 1)
                    else:
                        # whole word read; sum of word = 0 iff ... we need the sum:
                        # with r=0 the frontier is empty; a live state before the
                        # last letter has frontier sum determined; handled below.
                        nonadm += cnt * DEADLAST(A, M, a)
                    continue
                best = None
                for P in perms:
                    b = np.packbits(T[P]).tobytes()
                    if best is None or b < best:
                        best = b
                newstates[best] = newstates.get(best, 0) + cnt
        states = newstates
        front = newfront
        maxstates = max(maxstates, len(states))
        if verbose:
            print(f'  step {k} |front|={len(front)} states={len(states)}', flush=True)
    accepted_classes = len(states)
    return dict(nonadm_zero_sum=nonadm, maxstates=maxstates)


def DEADLAST(A, M, a):
    """Last vertex: frontier before it = edges into it; M[0,g] says whether the
    incoming values can sum (as -sum) to g.  The prefix sum s satisfies
    s = sum of outgoing frontier values (net), i.e. for any reachable assignment,
    -c = ... ; the word (prefix + a) has total sum s + a, and it is accepted iff
    M[0,a].  Since the state is live, s is determined: the letter g with M[0,g]
    true is unique (= -s ... ) by flow conservation; word sum zero iff a == that g."""
    live = [g for g in range(4) if M[0, g]]
    assert len(live) == 1, live   # conservation: only one value possible
    # Accepting letter g makes total sum 0 (since then a realisation exists).
    return 1 if a == live[0] else 0


if __name__ == '__main__':
    path = sys.argv[1]
    sel = None
    if len(sys.argv) > 2 and sys.argv[2] != 'all':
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
            out[A] = count_nonadmissible(G, A, order)
        out['time'] = round(time.time() - t0, 2)
        print(json.dumps(out), flush=True)
