"""Collect all KC failures from kc_*.out into kc_counterexamples.json (grouped by graph,pair), with structure info."""
import re, json, itertools, collections, networkx as nx, sys
files = sys.argv[1:]
d = collections.defaultdict(list)
for fn in files:
    for l in open(fn):
        m = re.match(r'FAIL g=\d+ (\S+) x=(\d+) y=(\d+) z=(\d+)', l)
        if m: d[(m.group(1), int(m.group(2)), int(m.group(3)))].append(int(m.group(4)))
info = {}
def struct(s):
    G = nx.from_graph6_bytes(s.encode())
    ec = nx.edge_connectivity(G); g = nx.girth(G)
    # cyclic edge-connectivity <= 3 test: nontrivial cuts of size <=3 with a cycle on both sides
    cyc = None
    for k in (1, 2, 3):
        for c in itertools.combinations(G.edges(), k):
            H = G.copy(); H.remove_edges_from(c)
            comps = list(nx.connected_components(H))
            if len(comps) > 1 and all(G.subgraph(K).number_of_edges() >= len(K) for K in comps):
                cyc = k; break
        if cyc: break
    return {'n': G.number_of_nodes(), 'edge_connectivity': ec, 'girth': g, 'cyclic_edge_connectivity': cyc if cyc else '>=4'}
out = []
for (s, x, y), zs in sorted(d.items()):
    if s not in info: info[s] = struct(s)
    out.append({'graph6': s, 'x': x, 'y': y, 'z': sorted(zs), **info[s]})
json.dump(out, open('kc_counterexamples.json', 'w'), indent=0)
for s, i in info.items(): print(s, i)
print(len(out), 'pairs', len(info), 'graphs')
