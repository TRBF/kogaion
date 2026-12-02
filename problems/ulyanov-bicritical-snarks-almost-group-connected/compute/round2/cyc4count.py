"""Count class-2 graphs by (girth, cyclically 4-edge-connected?) among 3-edge-connected ones. Usage: cyc4count.py file.g6"""
import sys, itertools, collections, networkx as nx
cnt = collections.Counter(); out = open(sys.argv[1] + '.cyc4', 'w')
for l in open(sys.argv[1]):
    s = l.strip(); G = nx.from_graph6_bytes(s.encode())
    if nx.edge_connectivity(G) < 3: cnt['ec<3'] += 1; continue
    c3 = False
    for c in itertools.combinations(G.edges(), 3):
        H = G.copy(); H.remove_edges_from(c)
        comps = list(nx.connected_components(H))
        if len(comps) > 1 and min(len(K) for K in comps) > 1: c3 = True; break
    g = nx.girth(G)
    cnt[('girth', g, 'cyc4' if not c3 else 'cyc3')] += 1
    if not c3: out.write(s + '\n')
print(sys.argv[1], dict(cnt))
