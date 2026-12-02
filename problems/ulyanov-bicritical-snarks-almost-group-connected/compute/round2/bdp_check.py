"""Independent check of bdp.c: set of boundaries by numpy DP with full base-4 vectors (no dropped vertex,
no t/beta bit tricks). Z4: digit arithmetic mod 4 with u:+a, v:-a ; Z2^2: digit XOR. Prints #non-admissible zero-sum b.
Usage: bdp_check.py < g6"""
import sys, numpy as np, networkx as nx
def run(n, E, z4):
    S = np.zeros(1, dtype=np.int64)
    for (u, v) in E:
        outs = []
        du = S // 4**u % 4; dv = S // 4**v % 4
        for a in (1, 2, 3):
            if z4: nu = (du + a) % 4; nv = (dv - a) % 4
            else: nu = du ^ a; nv = dv ^ a
            outs.append(S + (nu - du) * 4**u + (nv - dv) * 4**v)
        S = np.unique(np.concatenate(outs))
    return S
for line in sys.stdin:
    s = line.strip()
    if not s: continue
    G = nx.from_graph6_bytes(s.encode()); n = G.number_of_nodes()
    E = sorted(tuple(sorted(e)) for e in G.edges())
    res = []
    for z4 in (0, 1):
        S = run(n, E, z4)
        nzs = 4**(n - 1)  # number of zero-sum b (any group of order 4)
        res.append(nzs - len(S))
    print(s, 'nonadm_Z22=%d nonadm_Z4=%d' % tuple(res), flush=True)
