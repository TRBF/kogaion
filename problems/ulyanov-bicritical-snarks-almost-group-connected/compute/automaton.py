r"""Exact computation of the set of NON-admissible zero-sum boundaries of a cubic graph
for A = Z2^2 or Z4, via a determinised transfer automaton over a linear vertex order.

Method (exact, no sampling):
  Fix an order v_0..v_{n-1}; orient each edge from earlier to later endpoint.
  The frontier after step k is the list of edges with exactly one endpoint in
  {v_0..v_k}.  For a prefix b(v_0..v_k) let Sigma(prefix) be the set of assignments
  c: frontier -> A\{0} such that some nowhere-zero f on the edges already touched,
  agreeing with c on the frontier, has boundary b(v_i) at every processed v_i.
  Sigma(prefix + beta) is determined by Sigma(prefix) and beta (local rule at v_{k+1}),
  so we run the subset construction layer by layer, merging prefixes with equal Sigma.
  For every DFA state we keep, per partial sum s in A, the exact number of prefixes
  reaching it with sum s (Python ints), plus one representative prefix.
  A prefix whose Sigma becomes empty is dead: every zero-sum completion is a
  non-admissible boundary.  The final layer (frontier empty) has Sigma = {()} or empty.
  Output: exact number N of non-admissible zero-sum b (b=0 included), and examples.
  G is almost-A-connected  <=>  N == 1  (b = 0 is the one exception, which is
  non-admissible iff G has no nowhere-zero A-flow).
"""
import itertools
import sys
import time
import numpy as np
from common import add, neg, good_order


def local_matrices(group, r, a):
    """M[beta] : bool matrix (3^r x 3^a); entry 1 iff back-values x (entering) and
    forward values y (leaving) satisfy sum(y) - sum(x) == beta.  Values 1..3, index val-1."""
    M = np.zeros((4, 3 ** r, 3 ** a), dtype=np.float32)
    for i, xs in enumerate(itertools.product((1, 2, 3), repeat=r)):
        for j, ys in enumerate(itertools.product((1, 2, 3), repeat=a)):
            s = 0
            for y in ys:
                s = add(group, s, y)
            for x in xs:
                s = add(group, s, neg(group, x))
            M[s, i, j] = 1.0
    return M


def suffix_tables(group, letters_by_pos):
    """cnt[k][s] = number of strings for positions k..n-1 (allowed letters) with sum s."""
    n = len(letters_by_pos)
    cnt = [None] * (n + 1)
    cnt[n] = [1, 0, 0, 0]
    for k in range(n - 1, -1, -1):
        c = [0, 0, 0, 0]
        for x in letters_by_pos[k]:
            for s in range(4):
                if cnt[k + 1][s]:
                    c[add(group, x, s)] += cnt[k + 1][s]
        cnt[k] = c
    return cnt


def some_suffix(group, letters_by_pos, cnt, k, s, want_nonzero):
    """A string for positions k..n-1 with sum s (nonzero string if want_nonzero and possible)."""
    n = len(letters_by_pos)
    # simple DFS preferring nonzero letters if want_nonzero
    def rec(j, need, nz_needed):
        if j == n:
            return () if (need == 0 and not nz_needed) else None
        letters = sorted(letters_by_pos[j], key=lambda x: (x == 0) if nz_needed else (x != 0))
        for x in letters:
            rest = add(group, need, neg(group, x))
            if cnt[j + 1][rest] == 0:
                continue
            r = rec(j + 1, rest, nz_needed and x == 0)
            if r is not None:
                return (x,) + r
        return None
    return rec(k, s, want_nonzero)


def nonadmissible(G, group, order=None, allowed=None, max_examples=20, verbose=False, chunk_rows=4096):
    """Exact count of non-admissible zero-sum b (b restricted to allowed[v] at each v if given)
    plus up to max_examples explicit ones (dict vertex->value), nonzero ones listed first."""
    n = G.number_of_nodes()
    if order is None:
        order, _ = good_order(G)
    pos = {v: i for i, v in enumerate(order)}
    letters_by_pos = [tuple(allowed[v]) if allowed is not None else (0, 1, 2, 3) for v in order]
    cnt = suffix_tables(group, letters_by_pos)
    frontier = []
    states = np.ones((1, 1), dtype=np.uint8)
    counts = [[1, 0, 0, 0]]
    reps = [[(), None, None, None]]
    dead_total = 0
    dead_prefixes = []  # (prefix tuple, its sum)
    maxS = 1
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
        S = states.shape[0]
        R = 3 ** len(keep_idx)
        new_rows, new_counts, new_reps = [], [], []
        for start in range(0, S, chunk_rows):
            blk = states[start:start + chunk_rows].astype(np.float32)
            B = blk.shape[0]
            arr = blk.reshape((B,) + (3,) * w) if w > 0 else blk.reshape(B)
            perm = [0] + [1 + i for i in keep_idx] + [1 + i for i in back_idx]
            arr = np.transpose(arr, perm).reshape(B, R, 3 ** r)
            for beta in letters_by_pos[k]:
                nb = ((arr @ M[beta]) > 0).reshape(B, R * 3 ** a)
                alive = nb.any(axis=1)
                for bi in range(B):
                    si = start + bi
                    c = counts[si]
                    if not alive[bi]:
                        for s in range(4):
                            if c[s] == 0:
                                continue
                            s2 = add(group, s, beta)
                            ncomp = cnt[k + 1][neg(group, s2)]
                            if ncomp:
                                dead_total += c[s] * ncomp
                                if len(dead_prefixes) < 4 * max_examples:
                                    dead_prefixes.append((reps[si][s] + (beta,), s2))
                        continue
                    newc = [0, 0, 0, 0]
                    newr = [None] * 4
                    for s in range(4):
                        if c[s]:
                            s2 = add(group, s, beta)
                            newc[s2] += c[s]
                            if newr[s2] is None:
                                newr[s2] = reps[si][s] + (beta,)
                    new_rows.append(nb[bi])
                    new_counts.append(newc)
                    new_reps.append(newr)
        frontier = [frontier[i] for i in keep_idx] + fwd
        if not new_rows:
            break
        mat = np.array(new_rows, dtype=np.uint8)
        packed = np.packbits(mat, axis=1)
        _, first, inv = np.unique(packed, axis=0, return_index=True, return_inverse=True)
        inv = inv.reshape(-1)
        U = len(first)
        merged_c = [[0, 0, 0, 0] for _ in range(U)]
        merged_r = [[None] * 4 for _ in range(U)]
        for i, u in enumerate(inv):
            mc, mr, nc, nr = merged_c[u], merged_r[u], new_counts[i], new_reps[i]
            for s in range(4):
                if nc[s]:
                    mc[s] += nc[s]
                    if mr[s] is None:
                        mr[s] = nr[s]
        states = mat[first]
        counts, reps = merged_c, merged_r
        maxS = max(maxS, U)
        if verbose:
            print(f"  step {k}: frontier {len(frontier)} states {U}", file=sys.stderr, flush=True)
    examples = []
    for pre, s2 in dead_prefixes:
        nzpre = any(x != 0 for x in pre)
        suf = some_suffix(group, letters_by_pos, cnt, len(pre), neg(group, s2), not nzpre)
        if suf is None:
            suf = some_suffix(group, letters_by_pos, cnt, len(pre), neg(group, s2), False)
        full = pre + suf
        bd = {order[j]: full[j] for j in range(n)}
        if bd not in examples:
            examples.append(bd)
    examples.sort(key=lambda d: all(x == 0 for x in d.values()))
    return dead_total, examples[:max_examples], maxS, order


if __name__ == '__main__':
    from common import read_g6
    for g6, G in read_g6(sys.argv[1]):
        G = __import__('networkx').convert_node_labels_to_integers(G)
        for group in ('Z22', 'Z4'):
            t = time.time()
            N, ex, mS, order = nonadmissible(G, group, verbose='-v' in sys.argv)
            print(g6, group, 'nonadmissible_count', N, 'maxstates', mS, 'time %.1f' % (time.time() - t))
            if N > 1:
                print('  examples:', ex[:3])
