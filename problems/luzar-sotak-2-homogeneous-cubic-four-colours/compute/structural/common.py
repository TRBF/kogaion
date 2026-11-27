"""Shared SAT helpers for structural experiments on 2-homogeneous colourings.
A 'pole' setting: graph on vertex list; `constrained` = vertices whose open nbhd must have exactly
2 colours; all listed vertices are coloured, edges proper."""
import subprocess, itertools
from pysat.solvers import Cadical153

GENG = "/data/code/conjecturesgobrr/tools/nauty2_8_9/geng"

def g6_to_adj(s):
    s = s.strip().encode() if isinstance(s, str) else s.strip()
    data = [c - 63 for c in s]
    n = data[0]; bits = []
    for d in data[1:]:
        bits += [(d >> (5 - i)) & 1 for i in range(6)]
    adj = [[] for _ in range(n)]; k = 0
    for j in range(1, n):
        for i in range(j):
            if bits[k]:
                adj[i].append(j); adj[j].append(i)
            k += 1
    return [sorted(a) for a in adj]

def geng(n, extra=(), post=()):
    p = subprocess.run([GENG, "-cq", *extra, str(n), *post], capture_output=True, text=True)
    return [l for l in p.stdout.split("\n") if l]

class Enc:
    def __init__(self, nverts, k):
        self.n, self.k = nverts, k
        self.nv = nverts * k
        self.cl = []
        for v in range(nverts):
            self.cl.append([self.X(v, c) for c in range(k)])
            for c in range(k):
                for d in range(c + 1, k):
                    self.cl.append([-self.X(v, c), -self.X(v, d)])
    def X(self, v, c): return v * self.k + c + 1
    def new(self):
        self.nv += 1; return self.nv
    def neq(self, u, v):
        for c in range(self.k): self.cl.append([-self.X(u, c), -self.X(v, c)])
    def eq(self, u, v):
        for c in range(self.k):
            self.cl.append([-self.X(u, c), self.X(v, c)]); self.cl.append([self.X(u, c), -self.X(v, c)])
    def two_colours(self, nb, adjset):
        a, b, c3 = nb
        for c in range(self.k): self.cl.append([-self.X(a, c), -self.X(b, c), -self.X(c3, c)])
        big = []
        for (p, q) in ((a, b), (a, c3), (b, c3)):
            if q in adjset[p]: continue
            for c in range(self.k):
                y = self.new(); self.cl += [[-y, self.X(p, c)], [-y, self.X(q, c)]]; big.append(y)
        self.cl.append(big)
    def solve(self, assumptions=()):
        if any(len(c) == 0 for c in self.cl): return None
        with Cadical153(bootstrap_with=self.cl) as s:
            if not s.solve(assumptions=list(assumptions)): return None
            m = set(l for l in s.get_model() if l > 0)
            return [next(c for c in range(self.k) if self.X(v, c) in m) for v in range(self.n)]

def homog_enc(adj, k, constrained=None, edges=None):
    """adj: list of neighbour lists (whole vertex set). constrained: vertices with nbhd condition
    (default all, requires deg 3)."""
    n = len(adj)
    adjset = [set(a) for a in adj]
    e = Enc(n, k)
    for v in range(n):
        for u in adj[v]:
            if u > v: e.neq(u, v)
    for v in (range(n) if constrained is None else constrained):
        e.two_colours(adj[v], adjset)
    return e

def h_value(adj, kmax=None):
    n = len(adj)
    for k in (3, 4):
        e = homog_enc(adj, k); e.cl.append([e.X(0, 0)])
        if e.solve() is not None: return k
    e = homog_enc(adj, n)
    if e.solve() is None: return 'inf'
    for k in range(5, n + 1):
        if homog_enc(adj, k).solve() is not None: return k

def check(adj, col, constrained=None):
    n = len(adj)
    for v in range(n):
        for u in adj[v]:
            if col[u] == col[v]: return False
    for v in (range(n) if constrained is None else constrained):
        if len({col[u] for u in adj[v]}) != 2: return False
    return True

def split_structure(adj):
    """Return (phi, psi) with phi a nbhd-2-colouring (no monochromatic N(v)), psi equal on the
    phi-majority pair of every v, psi different on every phi-monochromatic edge; or None."""
    n = len(adj)
    P = lambda v: v + 1; S = lambda v: n + v + 1
    cl = []
    for v in range(n):
        a, b, c = adj[v]
        cl += [[P(a), P(b), P(c)], [-P(a), -P(b), -P(c)]]
        for (x, y) in ((a, b), (a, c), (b, c)):
            for sg in (1, -1):  # phi_x = phi_y = (sg>0) -> psi_x == psi_y
                cl.append([-sg * P(x), -sg * P(y), -S(x), S(y)])
                cl.append([-sg * P(x), -sg * P(y), S(x), -S(y)])
        for u in adj[v]:
            if u > v:
                for s1 in (1, -1):
                    for s2 in (1, -1):
                        cl.append([-s1 * P(u), -s1 * P(v), -s2 * S(u), -s2 * S(v)])
    with Cadical153(bootstrap_with=cl) as s:
        if not s.solve(): return None
        m = set(l for l in s.get_model() if l > 0)
        return [int(P(v) in m) for v in range(n)], [int(S(v) in m) for v in range(n)]
