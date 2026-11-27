"""Problem 5.1' / Conjecture C data.  For every 2-connected graph K with all degrees in {2,3}
(n vertices, at least one degree-2 vertex), compute h*(K) = min #colours of a proper colouring in
which every DEGREE-3 vertex sees exactly 2 colours (degree-2 vertices unconstrained); 'inf' if none.
Usage: free23.py n [res mod]"""
import sys, json
from common import *

def hstar(adj):
    n = len(adj); C3 = [v for v in range(n) if len(adj[v]) == 3]
    for k in (3, 4):
        e = homog_enc(adj, k, constrained=C3)
        col = e.solve()
        if col is not None:
            assert check(adj, col, constrained=C3); return k, col
    if homog_enc(adj, n, constrained=C3).solve() is None: return 'inf', None
    for k in range(5, n + 1):
        col = homog_enc(adj, k, constrained=C3).solve()
        if col is not None: return k, col

if __name__ == "__main__":
    n = int(sys.argv[1]); post = [f"{sys.argv[2]}/{sys.argv[3]}"] if len(sys.argv) > 3 else []
    tally = {}; special = []
    for g in geng(n, ["-C", "-d2", "-D3"], post):
        adj = g6_to_adj(g)
        d2 = sum(1 for a in adj if len(a) == 2)
        if d2 == 0: continue
        h, col = hstar(adj)
        key = f"h={h}"
        tally[key] = tally.get(key, 0) + 1
        if h == 'inf' or h >= 5: special.append({'g6': g, 'h': h, 'deg2': d2})
    print(n, json.dumps(tally), json.dumps(special), flush=True)
