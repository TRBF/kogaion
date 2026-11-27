"""For every connected cubic graph on n vertices: h(G), fall-3 (h==3), split structure.
Tally graphs with h<inf that have neither a fall 3-colouring nor a split structure."""
import sys, json
from common import *
n = int(sys.argv[1]); res = sys.argv[2] if len(sys.argv) > 2 else None
extra = ["-d3", "-D3"]
gs = geng(n, extra) if res is None else geng(n, extra + []) 
tally = {}; bad = []
for g in gs:
    adj = g6_to_adj(g)
    h = h_value(adj)
    sp = split_structure(adj)
    if sp is not None:
        phi, psi = sp
        col = [2 * a + b for a, b in zip(phi, psi)]
        assert check(adj, col), g
    key = f"h={h} split={sp is not None}"
    tally[key] = tally.get(key, 0) + 1
    if h != 'inf' and h != 3 and sp is None: bad.append(g)
    if h == 'inf': assert sp is None
print(n, json.dumps(tally), "h=4&nosplit:", bad[:20], len(bad))
