r"""Level 1, exact, meet-in-the-middle version (replaces the sampling cover for n >= 24).

Bad(G) = { T subset V, |T| even : no connected spanning subgraph H with odd(H) = T }.

Split a vertex order into L = order[:k], R = order[k:]; C = edges between L and R.
For a prefix p in {0,1}^L (odd/even pattern on L) the left NFA (stage1.nfa_step, never
closing a component) yields the set of left states (selection s: C -> {0,1}, partition of
the selected C-edges induced by the components of H restricted to L; every component
of H[L] touches a selected C-edge).  Likewise for R, processed in reverse order.
H = H_L u H_R is connected spanning with odd set (p,q) iff some left state l and right
state r have the same selection s (nonempty) and the join of their partitions on the
selected edges is a single block.  So, with A[p,l], B[q,r] incidence matrices and
Cmp[l,r] compatibility, (p,q) is Good iff (A Cmp B^T)[p,q] > 0.
"""
import itertools
import sys
import time
import numpy as np
import networkx as nx
from common import good_order
from stage1 import canon


def half_nfa(G, order, cut_edges_canon):
    """Run the NFA over `order` (a list of vertices), never closing components.
    Returns dict: prefix bitmask (bit j = letter of order[j]) -> frozenset of states,
    where a state is expressed on cut_edges_canon (list of frozenset edges)."""
    pos = {v: i for i, v in enumerate(order)}
    inside = set(order)
    frontier = []  # edges as (processed endpoint, other endpoint)
    layer = {0: frozenset([()])}
    for k, v in enumerate(order):
        back_idx = [i for i, e in enumerate(frontier) if e[1] == v]
        keep_idx = [i for i, e in enumerate(frontier) if e[1] != v]
        fwd = [(v, u) for u in G[v] if (u not in inside) or pos[u] > k]
        a = len(fwd)
        cache = {}
        new = {}
        for p, S in layer.items():
            nxt = (set(), set())
            for st in S:
                r = cache.get(st)
                if r is None:
                    r = ([], [])
                    back_lab = [st[i] for i in back_idx]
                    keep_lab = [st[i] for i in keep_idx]
                    nb = sum(1 for x in back_lab if x >= 0)
                    merged = set(x for x in back_lab if x >= 0)
                    for sel in itertools.product((0, 1), repeat=a):
                        deg = nb + sum(sel)
                        if deg == 0:
                            continue
                        NEW = 10 ** 6
                        lab = [NEW if (x >= 0 and x in merged) else x for x in keep_lab] + \
                              [NEW if s else -1 for s in sel]
                        if NEW not in lab:
                            continue  # component closed inside one half: never allowed
                        r[deg % 2].append(canon(lab))
                    cache[st] = r
                nxt[0].update(r[0])
                nxt[1].update(r[1])
            for letter in (0, 1):
                if nxt[letter]:
                    new[p | (letter << k)] = frozenset(nxt[letter])
        layer = new
        frontier = [frontier[i] for i in keep_idx] + fwd
    # express on canonical cut edge order
    fe = [frozenset(e) for e in frontier]
    assert sorted(map(sorted, fe)) == sorted(map(sorted, cut_edges_canon)), "frontier != cut"
    perm = [fe.index(e) for e in cut_edges_canon]
    out = {}
    for p, S in layer.items():
        out[p] = frozenset(canon([st[i] for i in perm]) for st in S)
    return out


def compatible(l, r):
    if tuple(x >= 0 for x in l) != tuple(x >= 0 for x in r):
        return False
    idx = [i for i, x in enumerate(l) if x >= 0]
    if not idx:
        return False
    # union-find on labels
    parent = {}

    def f(x):
        while parent.setdefault(x, x) != x:
            x = parent[x]
        return x
    for i in idx:
        a, b = f(('L', l[i])), f(('R', r[i]))
        if a != b:
            parent[a] = b
    roots = set(f(('L', l[i])) for i in idx) | set(f(('R', r[i])) for i in idx)
    return len(roots) == 1


def choose_split(G, order):
    n = len(order)
    pos = {v: i for i, v in enumerate(order)}
    best = None
    for k in range(max(1, n // 2 - 7), min(n - 1, n // 2 + 7) + 1):
        L = set(order[:k])
        w = sum(1 for u, v in G.edges() if (u in L) != (v in L))
        score = ((2 ** k + 2 ** (n - k)) * 2.5 ** w, abs(k - n / 2))
        if best is None or score < best[0]:
            best = (score, k)
    return best[1]


def compute_bad_mitm(G, order=None, verbose=False, max_bad=10 ** 6):
    n = G.number_of_nodes()
    if order is None:
        order, _ = good_order(G)
    k = choose_split(G, order)
    Lv, Rv = order[:k], order[k:][::-1]
    Ls = set(Lv)
    cut = sorted((frozenset(e) for e in G.edges() if (e[0] in Ls) != (e[1] in Ls)), key=lambda e: sorted(e))
    t = time.time()
    left = half_nfa(G, Lv, cut)
    right = half_nfa(G, Rv, cut)
    if verbose:
        print(f'  split k={k} cut={len(cut)} left prefixes {len(left)} right {len(right)} '
              f'({time.time() - t:.1f}s)', file=sys.stderr, flush=True)
    # classes
    def classes(d):
        idx = {}
        members = []
        for p, S in d.items():
            if S not in idx:
                idx[S] = len(members)
                members.append([])
            members[idx[S]].append(p)
        return list(idx.keys()), members
    Lc, Lm = classes(left)
    Rc, Rm = classes(right)
    lst = sorted(set().union(*Lc)) if Lc else []
    rst = sorted(set().union(*Rc)) if Rc else []
    li = {s: i for i, s in enumerate(lst)}
    ri = {s: i for i, s in enumerate(rst)}
    Cmp = np.zeros((len(lst), len(rst)), dtype=np.float32)
    byselR = {}
    for j, r in enumerate(rst):
        byselR.setdefault(tuple(x >= 0 for x in r), []).append(j)
    for i, l in enumerate(lst):
        for j in byselR.get(tuple(x >= 0 for x in l), []):
            if compatible(l, rst[j]):
                Cmp[i, j] = 1
    if verbose:
        print(f'  compat built ({time.time() - t:.1f}s)', file=sys.stderr, flush=True)
    # memory-conscious: process left classes in blocks, store only packed bit rows
    pad = (-len(rst)) % 64
    BLK = 2048
    Mp_blocks = []
    for s0 in range(0, len(Lc), BLK):
        Ablk = np.zeros((min(BLK, len(Lc) - s0), len(lst)), dtype=np.float32)
        for c in range(Ablk.shape[0]):
            for s in Lc[s0 + c]:
                Ablk[c, li[s]] = 1
        Mb = (Ablk @ Cmp) > 0
        Mp_blocks.append(np.packbits(np.pad(Mb, ((0, 0), (0, pad))), axis=1).view(np.uint64))
        del Ablk, Mb
    Mp_all = np.vstack(Mp_blocks)
    del Mp_blocks
    Mp, Minv = np.unique(Mp_all, axis=0, return_inverse=True)
    Minv = Minv.reshape(-1)
    del Mp_all
    Mu = Mp
    words = Mp.shape[1]
    Bp = np.zeros((len(Rc), words), dtype=np.uint64)
    for c, S in enumerate(Rc):
        row = np.zeros(len(rst) + pad, dtype=np.bool_)
        for s in S:
            row[ri[s]] = True
        Bp[c] = np.packbits(row).view(np.uint64)
    if verbose:
        print(f'  unique left rows {Mu.shape[0]} ({time.time() - t:.1f}s)', file=sys.stderr, flush=True)
    # rejected even strings: prefixes with NO state at all are also rejected
    nL, nR = k, n - k
    # parity counts per class
    def parcount(members):
        return [[sum(1 for p in m if bin(p).count('1') % 2 == par) for par in (0, 1)] for m in members]
    Lpc, Rpc = parcount(Lm), parcount(Rm)
    n_bad = 0
    # each class has a uniform parity (= parity of the number of selected cut edges)
    Lpar = np.array([0 if x[1] == 0 else 1 for x in Lpc])
    Rpar = np.array([0 if x[1] == 0 else 1 for x in Rpc])
    assert all(min(x) == 0 for x in Lpc) and all(min(x) == 0 for x in Rpc)
    rej = []
    groups = {}
    for ci, u in enumerate(Minv):
        groups.setdefault(int(u), []).append(ci)
    for u, cis in groups.items():
        acc_row = np.any(Bp & Mp[u], axis=1)
        for par in (0, 1):
            cs = [ci for ci in cis if Lpar[ci] == par]
            if not cs:
                continue
            js = np.nonzero((~acc_row) & (Rpar == par))[0]
            for cj in js:
                for ci in cs:
                    rej.append((ci, int(cj)))
                    if len(rej) > 5 * 10 ** 6:
                        raise RuntimeError('too many rejected class pairs')
    rej_pairs = rej
    for ci, cj in rej_pairs:
        n_bad += Lpc[ci][0] * Rpc[cj][0] + Lpc[ci][1] * Rpc[cj][1]
    # prefixes not present (dead) on either side
    deadL = [[(1 << nL) // 2 - Lpc_tot for Lpc_tot in (sum(x[0] for x in Lpc), sum(x[1] for x in Lpc))]]
    dL0 = 2 ** (nL - 1) - sum(x[0] for x in Lpc)
    dL1 = 2 ** (nL - 1) - sum(x[1] for x in Lpc)
    dR0 = 2 ** (nR - 1) - sum(x[0] for x in Rpc)
    dR1 = 2 ** (nR - 1) - sum(x[1] for x in Rpc)
    aR0, aR1 = 2 ** (nR - 1), 2 ** (nR - 1)
    # pairs where left dead (any right), plus left alive & right dead
    n_bad += dL0 * aR0 + dL1 * aR1
    n_bad += (2 ** (nL - 1) - dL0) * dR0 + (2 ** (nL - 1) - dL1) * dR1
    bad = []
    if n_bad <= max_bad:
        Lpos = {v: i for i, v in enumerate(Lv)}
        Rpos = {v: i for i, v in enumerate(Rv)}

        def toset(p, q):
            return frozenset([v for v in Lv if p >> Lpos[v] & 1] + [v for v in Rv if q >> Rpos[v] & 1])
        for ci, cj in rej_pairs:
            for p in Lm[ci]:
                for q in Rm[cj]:
                    if (bin(p).count('1') + bin(q).count('1')) % 2 == 0:
                        bad.append(toset(p, q))
        allL = set(left)
        allR = set(right)
        for p in range(1 << nL):
            if p in allL:
                continue
            for q in range(1 << nR):
                if (bin(p).count('1') + bin(q).count('1')) % 2 == 0:
                    bad.append(toset(p, q))
        for q in range(1 << nR):
            if q in allR:
                continue
            for p in allL:
                if (bin(p).count('1') + bin(q).count('1')) % 2 == 0:
                    bad.append(toset(p, q))
        assert len(bad) == n_bad
    return n_bad, bad, order


if __name__ == '__main__':
    from common import read_g6
    from collections import Counter
    for g6, G in read_g6(sys.argv[1]):
        G = nx.convert_node_labels_to_integers(G)
        t = time.time()
        nb, bad, _ = compute_bad_mitm(G, verbose='-v' in sys.argv)
        print(g6, 'n_bad', nb, 'sizes', sorted(Counter(len(T) for T in bad).items()), 'time %.1f' % (time.time() - t),
              flush=True)
