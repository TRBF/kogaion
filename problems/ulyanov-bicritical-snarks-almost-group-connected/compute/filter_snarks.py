"""Filter cubic graphs (graph6 on stdin/file) to snarks: not 3-edge-colourable (SAT),
cyclically 4-edge-connected, girth >= 5.  Usage: filter_snarks.py in.g6 out.g6"""
import sys
import networkx as nx
from props import colourable, cyclically_4_edge_connected, girth
cnt = [0, 0, 0]
with open(sys.argv[1]) as fi, open(sys.argv[2], 'w') as fo:
    for line in fi:
        line = line.strip()
        if not line:
            continue
        cnt[0] += 1
        G = nx.from_graph6_bytes(line.encode())
        if colourable(G):
            continue
        cnt[1] += 1
        if girth(G) >= 5 and cyclically_4_edge_connected(G):
            cnt[2] += 1
            fo.write(line + '\n')
print(sys.argv[1], 'graphs', cnt[0], 'class2', cnt[1], 'snarks', cnt[2])
