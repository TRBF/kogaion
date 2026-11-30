"""Second, independent method: nauty's countg --A computes the class (chromatic index - Delta + 1)
of each orbit representative graph (its own exact edge-colouring code, no SAT).
usage: nauty_class_check.py K [TIMEOUT_PER_GRAPH_SEC]"""
import sys, subprocess, os, time, networkx as nx
from xp import orbits, edges
R = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../..'))
k = int(sys.argv[1]); tl = float(sys.argv[2]) if len(sys.argv) > 2 else 60
res = {}; 
for S in sorted(orbits(k)):
    G = nx.Graph(); G.add_edges_from(edges(k, S))
    s = nx.to_graph6_bytes(G, header=False).decode().strip()
    t = time.time()
    try:
        o = subprocess.run([R + '/tools/nauty2_8_9/countg', '--A'], input=s + '\n', capture_output=True, text=True, timeout=tl).stdout
        c = o.split('class=')[1].split()[0]
    except subprocess.TimeoutExpired:
        c = 'timeout'
    res.setdefault(c, []).append(S)
    print(k, S, 'class', c, f'{time.time()-t:.2f}s', flush=True)
print(f'k={k} summary:', {c: len(v) for c, v in res.items()})
