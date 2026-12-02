"""Test: is the set of non-admissible b contained in / equal to the subgroup
S_R = { b : supp(b) within V(R), b sums to 0 on every component of the graph (V(R), R) },
R = pairs {u,v} with G-u-v not 3-edge-colourable?  (full lists from results_v1, n<=24)"""
import json, glob, collections
import networkx as nx
def gsum(g, xs):
    s = 0
    for x in xs:
        s = (s ^ x) if g == 'Z22' else (s + x) % 4
    return s
for f in sorted(glob.glob('results_v1/snarks_*.jsonl')):
    for l in open(f):
        r = json.loads(l)
        if r['bicritical']:
            continue
        R = nx.Graph(); R.add_edges_from(r['noncol_pairs'])
        comps = [sorted(c) for c in nx.connected_components(R)]
        cliques = all(R.subgraph(c).number_of_edges() == len(c)*(len(c)-1)//2 for c in comps)
        span = 1
        for c in comps: span *= 4 ** (len(c) - 1)
        out = [r['n'], 'Rcomps', [len(c) for c in comps], 'cliques', cliques, '|S_R|', span]
        for g in ('Z22', 'Z4'):
            L = r[g]['nonadmissible']
            VR = set(R.nodes())
            inside = all(all(b[v] == 0 for v in range(r['n']) if v not in VR) and
                         all(gsum(g, [b[v] for v in c]) == 0 for c in comps) for b in L)
            out += [g, len(L), 'subset_of_S_R', inside, 'equal', inside and len(L) == span]
        print(*out)
