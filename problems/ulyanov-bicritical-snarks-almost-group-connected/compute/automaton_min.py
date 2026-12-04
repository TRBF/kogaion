r"""Exact DECISION of almost-A-connectivity (A = Z2^2 or Z4) for a cubic graph, using the
transfer automaton of automaton.py with subset-domination pruning.

Notation as in automaton.py: for a prefix p = b(v_0..v_k), Sigma(p) is the set of frontier
assignments (values in A\{0}) extendable to a nowhere-zero f on the processed part
with boundary p.  For a suffix q, b = pq is admissible iff Sigma(p) meets Sigma_R(q).

Domination lemma (proof): Sigma(p beta) = T_beta(Sigma(p)) where T_beta is a union of
images of single assignments, hence monotone w.r.t. inclusion.  So if Sigma(p') is a subset
of Sigma(p) and sum(p') = sum(p), every suffix q that makes pq non-admissible also makes
p'q non-admissible, and both are zero-sum together.  If moreover p' is a nonzero prefix,
p'q is a nonzero non-admissible boundary.  Hence, for deciding whether some NONZERO
zero-sum b is non-admissible, we may discard p whenever a nonzero prefix p' with the same
partial sum has Sigma(p') a subset of Sigma(p) (p' != p).  The all-zero prefix is never used
to discard others (it can only witness b = 0 when the suffix is 0).

Death handling: when Sigma(p beta) is empty, every completion of p beta to a zero-sum b is
non-admissible; we report a violation iff some such completion is nonzero.

Returns (ok, witness): ok == True iff no nonzero zero-sum b is non-admissible, i.e. iff G
is almost-A-connected given that b = 0 is non-admissible (checked separately: the final
answer also reports whether b = 0 is admissible, i.e. whether a nowhere-zero A-flow exists).
witness = a non-admissible nonzero b as a dict vertex->value, if ok is False.
"""
import itertools
import sys
import time
import numpy as np
from common import add, neg, good_order
from automaton import local_matrices


def minimal_rows(rows, protect):
    """rows: uint8 packed matrix (N, B).  protect: index (or None) of the zero-prefix row,
    which is kept but never used to dominate.  Returns indices of rows kept: rows not
    dominated (non-strictly, ties broken by order) by another non-protected row."""
    N = rows.shape[0]
    if N <= 1:
        return list(range(N))
    pc = np.unpackbits(rows, axis=1).sum(axis=1)
    idx = np.argsort(pc, kind='stable')
    kept = []
    kept_mat = np.zeros((0, rows.shape[1]), dtype=np.uint8)
    dom_mat_list = []
    dom_mat = np.zeros((0, rows.shape[1]), dtype=np.uint8)
    pending = []
    for i in idx:
        x = rows[i]
        if dom_mat.shape[0] + len(pending) > 0:
            if pending:
                dom_mat = np.vstack([dom_mat, np.array(pending, dtype=np.uint8)])
                pending = []
            notx = np.bitwise_not(x)
            if np.any(np.all((dom_mat & notx) == 0, axis=1)):
                continue
        kept.append(int(i))
        if protect is None or i != protect:
            pending.append(x)
    return kept


def decide(G, group, order=None, verbose=False):
    n = G.number_of_nodes()
    if order is None:
        order, _ = good_order(G)
    pos = {v: i for i, v in enumerate(order)}
    frontier = []
    # each state: (row (bool np array len 3^w), s, zero_flag, prefix tuple)
    rows = np.ones((1, 1), dtype=np.uint8)
    sums = [0]
    zflags = [True]
    prefs = [()]
    maxS = 1
    zero_flow = None
    Mcache = {}
    for k, v in enumerate(order):
        back_idx = [i for i, e in enumerate(frontier) if e[1] == v]
        keep_idx = [i for i, e in enumerate(frontier) if e[1] != v]
        fwd = [(v, u) for u in G[v] if pos[u] > k]
        fwd.sort(key=lambda e: pos[e[1]])
        r, a, w = len(back_idx), len(fwd), len(frontier)
        if (r, a) not in Mcache:
            Mcache[(r, a)] = local_matrices(group, r, a)
        M = Mcache[(r, a)]
        S = rows.shape[0]
        R = 3 ** len(keep_idx)
        remaining = n - k - 1
        arr = rows.astype(np.float32)
        arr = arr.reshape((S,) + (3,) * w) if w > 0 else arr.reshape(S)
        perm = [0] + [1 + i for i in keep_idx] + [1 + i for i in back_idx]
        arr = np.transpose(arr, perm).reshape(S, R, 3 ** r)
        new_rows, new_s, new_z, new_p = [], [], [], []
        for beta in range(4):
            nb = ((arr @ M[beta]) > 0).reshape(S, R * 3 ** a)
            alive = nb.any(axis=1)
            for i in range(S):
                s2 = add(group, sums[i], beta)
                z2 = zflags[i] and beta == 0
                p2 = prefs[i] + (beta,)
                if not alive[i]:
                    viol = None
                    if remaining == 0:
                        if s2 == 0:
                            if not z2:
                                viol = p2
                            else:
                                zero_flow = False
                    elif not z2:
                        viol = p2 + (0,) * (remaining - 1) + (neg(group, s2),)
                    elif remaining >= 2:
                        viol = p2 + (1,) + (0,) * (remaining - 2) + (neg(group, 1),)
                    elif remaining == 1:
                        zero_flow = False  # only completion is b = 0
                    if viol is not None:
                        return False, {order[j]: viol[j] for j in range(n)}, maxS, order, zero_flow
                    continue
                if remaining == 0 and z2:
                    zero_flow = True
                new_rows.append(nb[i])
                new_s.append(s2)
                new_z.append(z2)
                new_p.append(p2)
        frontier = [frontier[i] for i in keep_idx] + fwd
        if not new_rows:
            break
        mat = np.packbits(np.array(new_rows, dtype=np.uint8), axis=1)
        # dedupe exact duplicates per (s) keeping zero prefix preferentially
        keep_all = []
        for sv in range(4):
            ids = [i for i in range(len(new_s)) if new_s[i] == sv]
            if not ids:
                continue
            sub = mat[ids]
            zp = None
            for jj, i in enumerate(ids):
                if new_z[i]:
                    zp = jj
            # put zero prefix first so ties do not discard it
            if zp is not None:
                order_ids = [zp] + [jj for jj in range(len(ids)) if jj != zp]
            else:
                order_ids = list(range(len(ids)))
            sub = sub[order_ids]
            kept = minimal_rows(sub, 0 if zp is not None else None)
            keep_all.extend(ids[order_ids[j]] for j in kept)
        rows = np.array([new_rows[i] for i in keep_all], dtype=np.uint8)
        sums = [new_s[i] for i in keep_all]
        zflags = [new_z[i] for i in keep_all]
        prefs = [new_p[i] for i in keep_all]
        maxS = max(maxS, len(keep_all))
        if verbose:
            print(f"  step {k}: frontier {len(frontier)} kept states {len(keep_all)} (from {len(new_rows)})",
                  file=sys.stderr, flush=True)
    return True, None, maxS, order, zero_flow


if __name__ == '__main__':
    import networkx as nx
    from common import read_g6
    for g6, G in read_g6(sys.argv[1]):
        G = nx.convert_node_labels_to_integers(G)
        for group in ('Z22', 'Z4'):
            t = time.time()
            ok, wit, mS, order, zf = decide(G, group, verbose='-v' in sys.argv)
            print(g6, group, 'almost_connected' if ok else 'FAILS', 'zero_flow_exists', zf,
                  'maxstates', mS, 'time %.1f' % (time.time() - t), wit if wit else '', flush=True)
