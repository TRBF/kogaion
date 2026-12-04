"""For NON-bicritical snarks: for pairs {x,y} with G-x-y colourable, does the Kempe cover reach all vertices?"""
import sys, json, itertools
import networkx as nx
from kempe3 import all_colourings
cnt=0
for line in open(sys.argv[1]):
    r = json.loads(line)
    if r.get('bicritical'): continue
    cnt+=1
    if cnt>int(sys.argv[2]): break
    G = nx.convert_node_labels_to_integers(nx.from_graph6_bytes(r['g6'].encode()))
    n = G.number_of_nodes()
    stats=[]
    for x, y in itertools.combinations(range(n), 2):
        E, cols = all_colourings(G, x, y)
        if not cols: continue
        reach=set()
        for f in cols:
            for d in (2,3):
                H=nx.Graph(); H.add_nodes_from(range(n)); H.add_edges_from(e for e,v in zip(E,f) if v!=d)
                reach |= nx.node_connected_component(H,x)
        stats.append(len(reach))
    print(r['g6'], 'colourable pairs', len(stats), 'pairs with incomplete cover', sum(1 for s in stats if s<n), 'min', min(stats))
