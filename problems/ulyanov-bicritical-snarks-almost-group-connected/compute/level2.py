r"""Level 2: for a fixed T1 (in Bad), find all non-admissible zero-sum b with T1(b) = T1.

Encoding of A in {Z4, Z2^2} on {0,1,2,3}: b(v) = t(v) + 2*beta(v) with t = 1_{T1}
(Z4: integer value; Z2^2: bits, 1=(1,0), 2=(0,1), 3=(1,1)).
Exact criterion (lemma, proof in report): b is admissible iff there is H subset E with
odd(H) = T1 and (beta + c_H) even on every component of (V,H) (isolated vertices
included), where f_H = 1 on H, 2 on E-H and c_H = bit1 of the boundary of f_H.
(Every nowhere-zero f is f_H + 2y with H = {e: f(e) in {1,3}}, y subset H; adding 2 on
an H-edge toggles bit1 of the boundary at both ends.)

Procedure:
  * sample many such H (random spanning tree Tr, then H = Tr xor Z with Z a T1+odd(Tr)-join
    using few tree edges), keep those with 2 components {K1,K2}: they cover the affine
    half-space {beta : <beta + c_H, 1_K1> = 0}.  The uncovered set U is contained in the
    affine subspace  { beta : <beta, 1_K1> = 1 + <c_H,1_K1> for all sampled H } intersected
    with the zero-sum parity condition.  Gaussian elimination over GF(2).
  * enumerate U (if dim small), drop beta covered by sampled H with >= 3 components,
    then decide each remaining b exactly by SAT (satcheck.admissible).
Every b reported admissible has an explicit witness (H or SAT model); every b reported
non-admissible is SAT-UNSAT.  Hence the output set is exact.
"""
import random
import sys
import numpy as np
from level1 import DSU, random_tree
from satcheck import admissible as sat_admissible, check_witness


def gadd(group, a, b):
    return (a ^ b) if group == 'Z22' else (a + b) % 4


def gneg(group, a):
    return a if group == 'Z22' else (-a) % 4


def tree_join(nodes_edges_adj, Dset):
    """Given a forest as adjacency dict and a set D (even on each tree), return the unique
    D-join inside the forest (list of edges) via leaf peeling."""
    adj = {v: set(nb) for v, nb in nodes_edges_adj.items()}
    par = set(Dset)
    join = []
    leaves = [v for v in adj if len(adj[v]) == 1]
    while leaves:
        v = leaves.pop()
        if len(adj[v]) != 1:
            continue
        u = next(iter(adj[v]))
        if v in par:
            join.append((v, u))
            par.discard(v)
            par.symmetric_difference_update({u})
        adj[v].discard(u)
        adj[u].discard(v)
        if len(adj[u]) == 1:
            leaves.append(u)
    assert not par, "parity not fixable in forest"
    return join


def sample_H(G, n, edges, T1, rng):
    tree, co = random_tree(n, edges, rng)
    deg = [0] * n
    for a, b in tree:
        deg[a] += 1
        deg[b] += 1
    D = set(v for v in range(n) if deg[v] % 2) ^ set(T1)
    # cotree components
    d = DSU(n)
    co_forest = []
    for a, b in co:
        if d.u(a, b):
            co_forest.append((a, b))
    comp = [d.f(v) for v in range(n)]
    odd_comps = set()
    cnt = {}
    for v in D:
        cnt[comp[v]] = cnt.get(comp[v], 0) ^ 1
    odd_comps = set(c for c, x in cnt.items() if x)
    # contracted graph on comps using tree edges; random spanning tree of it
    te = tree[:]
    rng.shuffle(te)
    d2 = DSU(n)
    ct_adj = {}
    ct_edge = {}
    for a, b in te:
        ca, cb = comp[a], comp[b]
        if ca == cb:
            continue
        if d2.u(ca, cb):
            ct_adj.setdefault(ca, set()).add(cb)
            ct_adj.setdefault(cb, set()).add(ca)
            ct_edge[(ca, cb)] = (a, b)
            ct_edge[(cb, ca)] = (a, b)
    Zt = []
    if odd_comps:
        for (x, y) in tree_join(ct_adj, odd_comps):
            Zt.append(ct_edge[(x, y)])
    D2 = set(D)
    for a, b in Zt:
        D2 ^= {a, b}
    co_adj = {v: set() for v in range(n)}
    for a, b in co_forest:
        co_adj[a].add(b)
        co_adj[b].add(a)
    Zc = tree_join({v: nb for v, nb in co_adj.items() if nb}, D2) if D2 else []
    Zt_set = set(frozenset(e) for e in Zt)
    H = [e for e in tree if frozenset(e) not in Zt_set] + [tuple(e) for e in Zc]
    return H


def H_data(G, n, group, H):
    """Return (components as bitmasks, c_H bitmask, odd set) for edge set H."""
    Hs = set(frozenset(e) for e in H)
    bd = [0] * n
    d = DSU(n)
    for (u, v) in G.edges():
        a, b = (u, v) if u < v else (v, u)
        val = 1 if frozenset((a, b)) in Hs else 2
        bd[a] = gadd(group, bd[a], val)
        bd[b] = gadd(group, bd[b], gneg(group, val))
        if val == 1:
            d.u(a, b)
    comps = {}
    for v in range(n):
        comps[d.f(v)] = comps.get(d.f(v), 0) | (1 << v)
    c = 0
    odd = 0
    for v in range(n):
        if bd[v] & 2:
            c |= 1 << v
        if bd[v] & 1:
            odd |= 1 << v
    return list(comps.values()), c, odd


class AffineSystem:
    """Rows (mask, rhs) over GF(2) in reduced form keyed by pivot bit."""
    def __init__(self):
        self.rows = {}
        self.inconsistent = False

    def add(self, mask, rhs):
        for p in sorted(self.rows, reverse=True):
            if mask >> p & 1:
                m, r = self.rows[p]
                mask ^= m
                rhs ^= r
        if mask == 0:
            if rhs:
                self.inconsistent = True
            return False
        p = mask.bit_length() - 1
        # eliminate p from others
        for q in list(self.rows):
            m, r = self.rows[q]
            if m >> p & 1:
                self.rows[q] = (m ^ mask, r ^ rhs)
        self.rows[p] = (mask, rhs)
        return True

    def rank(self):
        return len(self.rows)

    def enumerate(self, n, limit):
        free = [i for i in range(n) if i not in self.rows]
        if len(free) > limit:
            return None
        out = []
        for bits in range(1 << len(free)):
            x = 0
            for j, i in enumerate(free):
                if bits >> j & 1:
                    x |= 1 << i
            # determine pivots (rows are fully reduced: each pivot appears only in its row)
            for p, (m, r) in self.rows.items():
                val = r ^ (bin((m & ~(1 << p)) & x).count('1') & 1)
                if val:
                    x |= 1 << p
            out.append(x)
        return out


def level2(G, group, T1, rng_seed=0, max_samples=20000, enum_limit=20, verbose=False):
    n = G.number_of_nodes()
    edges = [tuple(e) for e in G.edges()]
    rng = random.Random(rng_seed)
    T1mask = sum(1 << v for v in T1)
    full = (1 << n) - 1
    sysA = AffineSystem()
    # zero-sum parity: Z4: |beta| = |T1|/2 mod 2 ; Z22: |beta| even
    p0 = (len(T1) // 2) % 2 if group == 'Z4' else 0
    sysA.add(full, p0)
    multi = []
    since_progress = 0
    samples = 0
    for samples in range(1, max_samples + 1):
        H = sample_H(G, n, edges, T1, rng)
        comps, c, odd = H_data(G, n, group, H)
        assert odd == T1mask, "internal error: H has wrong odd set"
        if len(comps) == 1:
            return {'connected_H_found': True, 'nonadmissible': [], 'samples': samples}
        if len(comps) == 2:
            K1 = comps[0]
            rhs = 1 ^ (bin(c & K1).count('1') & 1)
            if sysA.add(K1, rhs):
                since_progress = 0
            else:
                since_progress += 1
            if sysA.inconsistent:
                break
        else:
            if len(multi) < 2000:
                multi.append((comps, c))
            since_progress += 1
        if sysA.rank() == n or (since_progress > 600 and n - sysA.rank() <= enum_limit - 4) \
                or since_progress > 4000:
            break
    res = {'connected_H_found': False, 'samples': samples, 'rank': sysA.rank()}
    if sysA.inconsistent:
        res['nonadmissible'] = []
        res['uncovered_dim'] = -1
        return res
    U = sysA.enumerate(n, enum_limit)
    if U is None:
        res['error'] = 'uncovered affine subspace too large: dim %d' % (n - sysA.rank())
        return res
    res['uncovered_dim'] = n - sysA.rank()
    surv = []
    for beta in U:
        covered = False
        for comps, c in multi:
            x = beta ^ c
            if all(bin(x & K).count('1') % 2 == 0 for K in comps):
                covered = True
                break
        if not covered:
            surv.append(beta)
    res['after_multi'] = len(surv)
    nonadm = []
    for beta in surv:
        b = {v: ((T1mask >> v) & 1) + 2 * ((beta >> v) & 1) for v in range(n)}
        f = sat_admissible(G, group, b)
        if f is None:
            nonadm.append(b)
        else:
            assert check_witness(G, group, b, f)
    res['nonadmissible'] = nonadm
    return res
