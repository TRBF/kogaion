"""V1 DFA, version 3: identical automaton to v1dfa2.py (determinised boundary
automaton, Aut(A)-canonical states, death counted by remaining length) but
batched over states with numpy.  States are rows of a bool matrix; dedupe via
np.unique on packed rows."""
import sys, itertools, json, time
import numpy as np
import networkx as nx
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from v1dfa import best_order, add, neg, Z4, Z22
from v1dfa2 import AUT, perm_index

BATCH = 4000


def count_nonadmissible(G, A, order=None, verbose=False):
    if order is None:
        order = best_order(G)[1]
    pos = {v: i for i, v in enumerate(order)}
    n = len(order)
    front = []
    P = np.full((1, 1), 0x80, dtype=np.uint8)      # packed rows (1 bit: True)
    C = np.ones(1, dtype=np.int64)                 # multiplicities
    nonadm = 0
    maxstates = 1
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
        dvec = []
        for s in itertools.product((1, 2, 3), repeat=len(N)):
            d = 0
            for x in s:
                d = add(A, d, x)
            dvec.append(d)
        idx = {a: np.array([add(A, a, neg(A, d)) for d in dvec], dtype=np.int64) for a in range(4)}
        newfront = [front[i] for i in rest] + N
        w1, w2 = len(front), len(newfront)
        size_old, size_new = 3 ** w1, 3 ** w2
        perms = [perm_index(w2, sg) for sg in AUT[A]]
        Mrest = 3 ** len(rest)
        remaining = n - k - 1
        outP, outC = [], []
        for st in range(0, len(C), BATCH):
            Pb = P[st:st + BATCH]; Cb = C[st:st + BATCH]; B = len(Cb)
            S = np.unpackbits(Pb, axis=1, count=size_old).astype(bool).reshape((B,) + (3,) * w1)
            S2 = np.transpose(S, [0] + [1 + i for i in rest + R]).reshape(B, Mrest, 3 ** len(R))
            M = np.zeros((B, Mrest, 4), dtype=bool)
            for g in range(4):
                mk = (cvec == g)
                if mk.any():
                    M[:, :, g] = S2[:, :, mk].any(axis=2)
            for a in range(4):
                T = M[:, :, idx[a]].reshape(B, size_new)
                live = T.any(axis=1)
                if remaining >= 1:
                    nonadm += int(Cb[~live].sum()) * 4 ** (remaining - 1)
                # remaining == 0: a dead final word is never zero-sum (see v1dfa2.DEADLAST)
                T = T[live]; cc = Cb[live]
                if len(cc) == 0:
                    continue
                best = None
                for Pm in perms:
                    pk = np.packbits(T[:, Pm], axis=1)
                    if best is None:
                        best = pk
                    else:
                        # row-wise lexicographic min
                        diff = pk != best
                        first = np.argmax(diff, axis=1)
                        anyd = diff.any(axis=1)
                        rows = np.arange(len(pk))
                        smaller = anyd & (pk[rows, first] < best[rows, first])
                        best[smaller] = pk[smaller]
                outP.append(best); outC.append(cc)
        if not outP:
            P = np.zeros((0, 1), dtype=np.uint8); C = np.zeros(0, dtype=np.int64)
        else:
            allP = np.concatenate(outP); allC = np.concatenate(outC)
            view = np.ascontiguousarray(allP).view(np.dtype((np.void, allP.shape[1])))[:, 0]
            uniq, inv = np.unique(view, return_inverse=True)
            C = np.bincount(inv.reshape(-1), weights=None, minlength=len(uniq)).astype(np.int64) * 0
            np.add.at(C, inv.reshape(-1), allC)
            P = uniq.view(np.uint8).reshape(len(uniq), allP.shape[1])
            del allP, allC, view, uniq, inv
        front = newfront
        maxstates = max(maxstates, len(C))
        if verbose:
            print(f'  step {k} |front|={w2} states={len(C)}', flush=True)
    return dict(nonadm_zero_sum=nonadm, maxstates=maxstates)


if __name__ == '__main__':
    path = sys.argv[1]
    sel = None
    if len(sys.argv) > 2 and sys.argv[2] != 'all':
        sel = [int(x) for x in sys.argv[2].split(',')]
    verbose = len(sys.argv) > 3
    with open(path, 'rb') as fh:
        lines = [l.strip() for l in fh if l.strip()]
    for i in (sel if sel is not None else range(len(lines))):
        line = lines[i]
        G = nx.from_graph6_bytes(line)
        t0 = time.time()
        w, order = best_order(G)
        out = {'idx': i, 'g6': line.decode(), 'width': w}
        for A in (Z22, Z4):
            out[A] = count_nonadmissible(G, A, order, verbose=verbose)
        out['time'] = round(time.time() - t0, 2)
        print(json.dumps(out), flush=True)
