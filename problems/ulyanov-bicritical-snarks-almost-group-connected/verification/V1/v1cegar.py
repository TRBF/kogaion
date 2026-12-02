"""Per-T exact decision: exists connected spanning H with odd(H)=T?
Encode M = E \\ H: deg_M(v) = 1 if v notin T, deg_M(v) in {0,2} if v in T
(cubic: deg_H = 3 - deg_M, so odd(H) = T and deg_H >= 1).  Connectivity of H by
lazily added cut clauses (each cut delta(S) must contain an H-edge); cut clauses
are valid for all T, so one incremental solver serves all T (T via assumptions)."""
import itertools, networkx as nx
from pysat.solvers import Solver
class PerT:
    def __init__(self, G, E):
        self.G, self.E = G, E; n = G.number_of_nodes(); self.n = n
        self.m = {i: i + 1 for i in range(len(E))}           # var: edge in M
        self.t = {v: len(E) + 1 + v for v in range(n)}        # var: v in T
        self.s = Solver(name='cd15'); s = self.s
        inc = {v: [i for i, e in enumerate(E) if v in e] for v in range(n)}
        self.inc = inc
        for v in range(n):
            a, b, c = [self.m[i] for i in inc[v]]
            tv = self.t[v]
            # v notin T: exactly one of a,b,c
            s.add_clause([tv, a, b, c])
            for x, y in itertools.combinations((a, b, c), 2):
                s.add_clause([tv, -x, -y])
            # v in T: deg in {0,2}: forbid 1 and 3
            for x in (a, b, c):
                others = [y for y in (a, b, c) if y != x]
                s.add_clause([-tv, -x] + others)   # not exactly x alone
            s.add_clause([-tv, -a, -b, -c])
        self.cuts = 0
    def solve(self, T):
        ass = [(self.t[v] if (T >> v) & 1 else -self.t[v]) for v in range(self.n)]
        while True:
            if not self.s.solve(assumptions=ass):
                return None
            mod = set(l for l in self.s.get_model() if l > 0)
            H = [i for i in range(len(self.E)) if self.m[i] not in mod]
            Hg = nx.Graph(); Hg.add_nodes_from(range(self.n)); Hg.add_edges_from(self.E[i] for i in H)
            comps = list(nx.connected_components(Hg))
            if len(comps) == 1:
                return H
            for C in comps:
                cut = [i for i, (u, v) in enumerate(self.E) if (u in C) != (v in C)]
                self.s.add_clause([-self.m[i] for i in cut]); self.cuts += 1
