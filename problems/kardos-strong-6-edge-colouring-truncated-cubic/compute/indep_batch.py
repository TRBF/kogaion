import sys, time
import networkx as nx
from indep_check import trunc_nx, square_line, cpsat_colourable
res = {True: 0, False: 0, None: 0}
t = time.time()
for line in open(sys.argv[1]):
    g = line.strip()
    G = nx.from_graph6_bytes(g.encode())
    r = cpsat_colourable(square_line(trunc_nx(nx.MultiGraph(G))), 6, tlimit=120)
    res[r] += 1
    if r is not True: print('NOT-OK', g, r, flush=True)
print('CP-SAT results', res, 'secs', round(time.time() - t))
