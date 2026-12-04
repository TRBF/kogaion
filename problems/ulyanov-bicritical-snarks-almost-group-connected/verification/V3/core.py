"""V3 independent verification core (own code, no lab imports)."""
import itertools, sys
import numpy as np

def g6_decode(s):
    s = s.strip()
    data = [ord(c) - 63 for c in s]
    if data[0] < 63:
        n = data[0]; data = data[1:]
    else:
        n = (data[1] << 12) | (data[2] << 6) | data[3]; data = data[4:]
    bits = []
    for d in data:
        for k in range(5, -1, -1):
            bits.append((d >> k) & 1)
    edges = []
    idx = 0
    for j in range(1, n):
        for i in range(j):
            if bits[idx]:
                edges.append((i, j))
            idx += 1
    return n, edges

def adj(n, edges):
    A = [[] for _ in range(n)]
    for k, (u, v) in enumerate(edges):
        A[u].append((v, k)); A[v].append((u, k))
    return A

def colourable(n, edges, removed=()):
    """proper 3-edge-colouring of graph minus vertices in removed (backtracking)."""
    rem = set(removed)
    E = [(u, v) for (u, v) in edges if u not in rem and v not in rem]
    if not E:
        return True
    # order edges by BFS
    inc = [[] for _ in range(n)]
    for k, (u, v) in enumerate(E):
        inc[u].append(k); inc[v].append(k)
    order = []
    seen = set()
    for s in range(len(E)):
        if s in seen: continue
        stack = [s]; seen.add(s)
        while stack:
            k = stack.pop(0); order.append(k)
            for w in E[k]:
                for k2 in inc[w]:
                    if k2 not in seen:
                        seen.add(k2); stack.append(k2)
    col = [0] * len(E)
    used = [0] * n  # bitmask of colours at vertex
    def bt(i):
        if i == len(order):
            return True
        k = order[i]; u, v = E[k]
        for c in (1, 2, 4):
            if not (used[u] & c) and not (used[v] & c):
                used[u] |= c; used[v] |= c; col[k] = c
                if bt(i + 1): return True
                used[u] ^= c; used[v] ^= c
        return False
    sys.setrecursionlimit(10000)
    return bt(0)

def girth(n, edges):
    A = adj(n, edges)
    best = 10**9
    for s in range(n):
        dist = {s: 0}; par = {s: -1}; q = [s]
        for x in q:
            for y, _ in A[x]:
                if y not in dist:
                    dist[y] = dist[x] + 1; par[y] = x; q.append(y)
                elif par[x] != y:
                    best = min(best, dist[x] + dist[y] + 1)
    return best

def cyc_edge_conn_ge4(n, edges):
    """True iff no edge cut of size <=3 separates two cycle-containing parts."""
    m = len(edges)
    for k in range(1, 4):
        for cut in itertools.combinations(range(m), k):
            cs = set(cut)
            rest = [edges[i] for i in range(m) if i not in cs]
            # components
            p = list(range(n))
            def f(x):
                while p[x] != x:
                    p[x] = p[p[x]]; x = p[x]
                return x
            for u, v in rest:
                p[f(u)] = f(v)
            comps = {}
            for x in range(n):
                comps.setdefault(f(x), []).append(x)
            if len(comps) < 2: continue
            cyc = 0
            for r, vs in comps.items():
                S = set(vs)
                ne = sum(1 for u, v in rest if u in S)
                if ne >= len(vs): cyc += 1
            if cyc >= 2:
                return False
    return True

# ---------- exact admissible sets via DP over edges -----------
def dp_admissible(n, edges, group, counts=False):
    """returns (states, counts) of boundaries of nz f; encoding 2 bits per vertex.
    Z22: value t+2beta, XOR addition. Z4: integer mod 4; edge (u,v) oriented u->v."""
    st = np.zeros(1, dtype=np.int64); ct = np.ones(1, dtype=np.int64)
    for (u, v) in edges:
        parts = []; cparts = []
        for a in (1, 2, 3):
            if group == 'Z22':
                parts.append(st ^ (a << (2 * u)) ^ (a << (2 * v)))
            else:
                x = st
                du = (x >> (2 * u)) & 3
                x = x - (du << (2 * u)) + (((du + a) & 3) << (2 * u))
                dv = (x >> (2 * v)) & 3
                x = x - (dv << (2 * v)) + (((dv - a) & 3) << (2 * v))
                parts.append(x)
            cparts.append(ct)
        allst = np.concatenate(parts)
        if counts:
            allc = np.concatenate(cparts)
            st, inv = np.unique(allst, return_inverse=True)
            ct = np.bincount(inv, weights=allc).astype(np.int64)
        else:
            st = np.unique(allst); ct = np.ones(len(st), dtype=np.int64)
    return st, ct

def zero_sum_all(n, group):
    """all zero-sum boundaries as encoded ints"""
    N = 4 ** n
    allb = np.arange(N, dtype=np.int64)
    if group == 'Z22':
        acc = np.zeros(N, dtype=np.int64)
        for v in range(n):
            acc ^= (allb >> (2 * v)) & 3
    else:
        acc = np.zeros(N, dtype=np.int64)
        for v in range(n):
            acc += (allb >> (2 * v)) & 3
        acc &= 3
    return allb[acc == 0]

def decode(b, n):
    return [(b >> (2 * v)) & 3 for v in range(n)]

def encode(vals):
    return sum(int(a) << (2 * v) for v, a in enumerate(vals))
