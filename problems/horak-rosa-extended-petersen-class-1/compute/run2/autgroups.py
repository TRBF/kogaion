"""|Aut(XP(2n,S))| for every orbit representative, via nauty countg --a (graph6 input).
usage: autgroups.py K   -> prints histogram of group orders (and the S with |Aut| > 2n)."""
import sys, subprocess, os, networkx as nx
from collections import Counter
from xp import orbits, edges
R = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../..'))
k = int(sys.argv[1]); n = 4 * k + 1
reps = sorted(orbits(k)); g6 = []
for S in reps:
    G = nx.Graph(); G.add_nodes_from(range(2 * n)); G.add_edges_from(edges(k, S))
    g6.append(nx.to_graph6_bytes(G, header=False).decode().strip())
H = Counter(); big = []
for S, s in zip(reps, g6):
    o = subprocess.run([R + '/tools/nauty2_8_9/countg', '--a'], input=s + '\n', capture_output=True, text=True).stdout
    g = int(o.split('groupsize=')[1].split()[0])
    H[g] += 1
    if g != 2 * n: big.append((S, g))
print(f'k={k} n={n} 2n={2*n}', dict(H))
for b in big: print('  ', b)
