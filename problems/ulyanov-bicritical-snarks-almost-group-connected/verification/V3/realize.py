"""enumerate nz realizations f of b by backtracking (own code). Z22: XOR; Z4: edge (u,v) u->v."""
import sys
sys.setrecursionlimit(100000)

def realizations(n, edges, b, group, limit=None):
    m = len(edges)
    inc = [[] for _ in range(n)]
    for k, (u, v) in enumerate(edges):
        inc[u].append(k); inc[v].append(k)
    # BFS edge order
    order = []; seen = set(); q = [0]; seenv = {0}
    for x in q:
        for k in inc[x]:
            if k not in seen:
                seen.add(k); order.append(k)
            u, v = edges[k]
            for y in (u, v):
                if y not in seenv: seenv.add(y); q.append(y)
    for k in range(m):
        if k not in seen: order.append(k)
    rem = [3] * n; part = [0] * n
    f = [0] * m
    out = []
    def add(x, a):  # contribution of value a on edge to vertex x's boundary
        return a
    def contrib(k, x, a):
        if group == 'Z22': return a
        u, v = edges[k]
        return a if x == u else (-a) & 3
    def op(s, c):
        return s ^ c if group == 'Z22' else (s + c) & 3
    def bt(i):
        if limit and len(out) >= limit: return
        if i == m:
            out.append(tuple(f)); return
        k = order[i]; u, v = edges[k]
        for a in (1, 2, 3):
            ok = True
            nu = op(part[u], contrib(k, u, a)); nv = op(part[v], contrib(k, v, a))
            if rem[u] == 1 and nu != b[u]: continue
            if rem[v] == 1 and nv != b[v]: continue
            pu, pv = part[u], part[v]
            part[u] = nu; part[v] = nv; rem[u] -= 1; rem[v] -= 1; f[k] = a
            bt(i + 1)
            part[u] = pu; part[v] = pv; rem[u] += 1; rem[v] += 1
    bt(0)
    return out

def comp_x(n, edges, f, d, x):
    A = [[] for _ in range(n)]
    for k, (u, v) in enumerate(edges):
        if f[k] != d:
            A[u].append(v); A[v].append(u)
    seen = {x}; q = [x]
    for y in q:
        for z in A[y]:
            if z not in seen: seen.add(z); q.append(z)
    return seen
