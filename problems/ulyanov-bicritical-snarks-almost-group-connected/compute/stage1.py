r"""Stage 1: compute Bad(G) = { T subset V, |T| even : there is NO connected spanning
subgraph H of G (every vertex of degree >= 1, (V,H) connected) whose odd-degree vertex
set is exactly T }.

Lemma (used by the pipeline, proof in report): for A in {Z4, Z2^2} encode A = {0,1,2,3}
with K = {0,2} a subgroup and A/K = Z2 (Z4: parity; Z2^2: first bit, 1=(1,0),2=(0,1),3=(1,1)).
For b with sum 0 let T1(b) = { v : b(v) in {1,3} }.  If T1(b) is NOT in Bad(G) then b is
admissible.  Hence every non-admissible b has T1(b) in Bad(G).

Algorithm: determinised transfer automaton over a vertex order, binary letters
(letter = 1 iff v in T).  NFA state = tuple over frontier edges: -1 (edge not in H) or a
canonical component label (components of H restricted to processed vertices, which must
all still touch the frontier unless everything is finished).
Output: layered DFA; we enumerate all rejected even strings (= Bad) by DFS.
"""
import itertools
import sys
import time
from common import good_order


def canon(labels):
    m = {}
    out = []
    for x in labels:
        if x < 0:
            out.append(-1)
        else:
            if x not in m:
                m[x] = len(m)
            out.append(m[x])
    return tuple(out)


def compute_bad(G, order=None, verbose=False, max_bad=10 ** 7):
    n = G.number_of_nodes()
    if order is None:
        order, _ = good_order(G)
    pos = {v: i for i, v in enumerate(order)}
    frontier = []
    # layer: dict key=(frozenset of NFA states, parity) -> state id
    layer_states = [(frozenset([()]), 0)]
    layers_trans = []  # per step: list over states of (next_id_for_letter0, next_id_for_letter1) (None = dead)
    for k, v in enumerate(order):
        back_idx = [i for i, e in enumerate(frontier) if e[1] == v]
        keep_idx = [i for i, e in enumerate(frontier) if e[1] != v]
        fwd = [(v, u) for u in G[v] if pos[u] > k]
        a = len(fwd)
        last = (k == n - 1)
        new_index = {}
        new_list = []
        trans = []
        cache = {}
        for (S, par) in layer_states:
            nxt = [set(), set()]
            for st in S:
                if st in cache:
                    res = cache[st]
                else:
                    res = ([], [])
                    back_lab = [st[i] for i in back_idx]
                    keep_lab = [st[i] for i in keep_idx]
                    nb = sum(1 for x in back_lab if x >= 0)
                    merged = set(x for x in back_lab if x >= 0)
                    for sel in itertools.product((0, 1), repeat=a):
                        deg = nb + sum(sel)
                        if deg == 0:
                            continue
                        NEW = 10 ** 6
                        new_keep = [NEW if (x >= 0 and x in merged) else x for x in keep_lab]
                        new_fwd = [NEW if s else -1 for s in sel]
                        lab = new_keep + new_fwd
                        # closure check: did v's component lose all frontier edges?
                        if NEW not in lab:
                            # v's component is closed: allowed only if nothing else remains
                            if not last or any(x >= 0 for x in lab):
                                continue
                        # other components (not merged) persist on keep edges automatically
                        # (a component with label not in merged only had keep edges / back edges;
                        #  if it had back edges it is merged).
                        res[deg % 2].append(canon(lab))
                    cache[st] = res
                nxt[0].update(res[0])
                nxt[1].update(res[1])
            tr = []
            for letter in (0, 1):
                if not nxt[letter]:
                    tr.append(None)
                    continue
                key = (frozenset(nxt[letter]), par ^ letter)
                if key not in new_index:
                    new_index[key] = len(new_list)
                    new_list.append(key)
                tr.append(new_index[key])
            trans.append(tr)
        layers_trans.append(trans)
        frontier = [frontier[i] for i in keep_idx] + [(v, u) for u in G[v] if pos[u] > k]
        # NB fwd ordering must match the construction above
        layer_states = new_list
        if verbose:
            print(f"  step {k}: frontier {len(frontier)} DFA states {len(new_list)} "
                  f"max NFA set {max((len(s) for s, _ in new_list), default=0)}", file=sys.stderr, flush=True)
    # accept: final states with S == {()} ; parity irrelevant (accepted strings are even)
    final_acc = [S == frozenset([()]) for (S, par) in layer_states]
    final_par = [par for (S, par) in layer_states]
    # enumerate rejected even strings by DFS with counting
    # count[k][i] = number of rejected even-completions ... we need parity: track parity of suffix needed
    # Precompute rej[k][i][p] = number of suffixes from state i at layer k (before step k) that lead to
    # rejection with suffix parity p.
    L = n
    # rej_dead[r][p] = number of strings of length r with parity p = 2^(r-1) for r>=1, (p==0) for r==0
    def free(r, p):
        if r == 0:
            return 1 if p == 0 else 0
        return 2 ** (r - 1)
    rej = [None] * (L + 1)
    rej[L] = [[0 if final_acc[i] else 1, 0] for i in range(len(layer_states))]
    for k in range(L - 1, -1, -1):
        trans = layers_trans[k]
        cur = []
        rem = L - k - 1
        for tr in trans:
            c = [0, 0]
            for letter in (0, 1):
                for p in (0, 1):
                    q = p ^ letter
                    if tr[letter] is None:
                        c[p] += free(rem, q)
                    else:
                        c[p] += rej[k + 1][tr[letter]][q]
            cur.append(c)
        rej[k] = cur
    n_bad = rej[0][0][0]  # start parity 0, need total parity even
    bad = []
    if n_bad <= max_bad:
        # DFS enumeration
        def dfs(k, i, need, prefix):
            if k == L:
                if not final_acc[i] and need == 0:
                    bad.append(prefix)
                return
            tr = layers_trans[k][i]
            for letter in (0, 1):
                q = need ^ letter
                p2 = prefix | (letter << k)
                if tr[letter] is None:
                    rem = L - k - 1
                    for bits in range(2 ** rem):
                        if bin(bits).count('1') % 2 == q:
                            bad.append(p2 | (bits << (k + 1)))
                elif rej[k + 1][tr[letter]][q] > 0:
                    dfs(k + 1, tr[letter], q, p2)
        sys.setrecursionlimit(10000)
        dfs(0, 0, 0, 0)
    # convert to vertex sets
    bad_sets = [frozenset(order[j] for j in range(n) if T >> j & 1) for T in bad]
    return n_bad, bad_sets, order


if __name__ == '__main__':
    import networkx as nx
    from common import read_g6
    for g6, G in read_g6(sys.argv[1]):
        G = nx.convert_node_labels_to_integers(G)
        t = time.time()
        nb, bad, order = compute_bad(G, verbose='-v' in sys.argv)
        from collections import Counter
        print(g6, 'n_bad', nb, 'sizes', sorted(Counter(len(T) for T in bad).items()), 'time %.1f' % (time.time() - t))


def make_step_fn(G, order):
    """Precompute per-step data for the NFA (connected spanning subgraph with odd set T)."""
    n = len(order)
    pos = {v: i for i, v in enumerate(order)}
    frontier = []
    steps = []
    for k, v in enumerate(order):
        back_idx = [i for i, e in enumerate(frontier) if e[1] == v]
        keep_idx = [i for i, e in enumerate(frontier) if e[1] != v]
        fwd = [(v, u) for u in G[v] if pos[u] > k]
        steps.append((back_idx, keep_idx, len(fwd), k == n - 1))
        frontier = [frontier[i] for i in keep_idx] + fwd
    return steps


def nfa_step(st, back_idx, keep_idx, a, last):
    res = ([], [])
    back_lab = [st[i] for i in back_idx]
    keep_lab = [st[i] for i in keep_idx]
    nb = sum(1 for x in back_lab if x >= 0)
    merged = set(x for x in back_lab if x >= 0)
    for sel in itertools.product((0, 1), repeat=a):
        deg = nb + sum(sel)
        if deg == 0:
            continue
        NEW = 10 ** 6
        lab = [NEW if (x >= 0 and x in merged) else x for x in keep_lab] + [NEW if s else -1 for s in sel]
        if NEW not in lab:
            if not last or any(x >= 0 for x in lab):
                continue
        res[deg % 2].append(canon(lab))
    return res


def is_good(steps, order, T, cache=None):
    """Exact: True iff G has a connected spanning subgraph whose odd-degree set is T."""
    if cache is None:
        cache = {}
    S = {()}
    for k, v in enumerate(order):
        letter = 1 if v in T else 0
        back_idx, keep_idx, a, last = steps[k]
        nxt = set()
        for st in S:
            key = (k, st)
            r = cache.get(key)
            if r is None:
                r = nfa_step(st, back_idx, keep_idx, a, last)
                cache[key] = r
            nxt.update(r[letter])
        S = nxt
        if not S:
            return False
    return () in S
