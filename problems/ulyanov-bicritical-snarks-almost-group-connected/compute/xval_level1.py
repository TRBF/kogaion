"""Cross-validate level-1 Bad sets: meet-in-the-middle (exact) vs sampling cover + per-T NFA (exact).
Usage: xval_level1.py file.g6 [max_graphs]"""
import sys, time
import networkx as nx
from common import read_g6
from level1 import compute_bad_cover
from level1_mitm import compute_bad_mitm
maxg = int(sys.argv[2]) if len(sys.argv) > 2 else 10 ** 9
for g6, G in read_g6(sys.argv[1])[:maxg]:
    G = nx.convert_node_labels_to_integers(G)
    t = time.time()
    a = set(compute_bad_cover(G)[0])
    b = set(compute_bad_mitm(G)[1])
    print(g6, len(a), len(b), 'MATCH' if a == b else 'MISMATCH', '%.1fs' % (time.time() - t), flush=True)
