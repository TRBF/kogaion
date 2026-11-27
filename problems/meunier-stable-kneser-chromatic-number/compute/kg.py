"""Build s-stable Kneser graph KG_s(n,k) exactly. Two independent enumerators."""
import itertools, math
from fractions import Fraction

def stable_sets_A(n, k, s):
    """Brute force: all k-subsets of {0..n-1} with s <= |i-j| <= n-s for all distinct i,j."""
    out = []
    for K in itertools.combinations(range(n), k):
        if all(s <= abs(i - j) <= n - s for i, j in itertools.combinations(K, 2)):
            out.append(frozenset(K))
    return out

def stable_sets_B(n, k, s):
    """Recursive: increasing sequences with consecutive gaps >= s and wrap gap (a0+n-a_last) >= s."""
    out = []
    def rec(seq):
        if len(seq) == k:
            if seq[0] + n - seq[-1] >= s:
                out.append(frozenset(seq))
            return
        start = seq[-1] + s if seq else 0
        for x in range(start, n):
            rec(seq + [x])
    rec([])
    return out

def formula_count(n, k, s):
    m = n - (s - 1) * k
    return Fraction(n, m) * math.comb(m, k)

def build(n, k, s, check=True):
    V = sorted(stable_sets_B(n, k, s), key=lambda K: sorted(K))
    if check:
        A = set(stable_sets_A(n, k, s))
        assert A == set(V), "enumerators disagree"
        assert formula_count(n, k, s) == len(V), (formula_count(n, k, s), len(V))
    masks = [sum(1 << i for i in K) for K in V]
    adj = [[] for _ in V]
    E = []
    for a in range(len(V)):
        ma = masks[a]
        for b in range(a + 1, len(V)):
            if ma & masks[b] == 0:
                E.append((a, b)); adj[a].append(b); adj[b].append(a)
    return V, masks, E, adj

def standard_colouring(n, k, s, V):
    """colour = min(K)+1 if min(K) <= n-sk+s-2 (0-based), else the single leftover set gets colour n-sk+s."""
    t = n - s * k + s
    col = []
    for K in V:
        m = min(K)
        col.append(m + 1 if m <= t - 2 else t)
    return col

def is_proper(V, col):
    for a in range(len(V)):
        for b in range(a + 1, len(V)):
            if not (V[a] & V[b]) and col[a] == col[b]:
                return False
    return True
