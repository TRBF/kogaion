"""Classify class-2 graphs by edge-connectivity / girth and KC failure. Usage: classify.py n"""
import sys, re, collections, networkx as nx
n = sys.argv[1]
fails = collections.defaultdict(set)
for l in open(sys.argv[2] if len(sys.argv)>2 else f'kc_{n}.out'):
    if l.startswith('FAIL'):
        m = re.match(r'FAIL g=(\d+) (\S+) x=(\d+) y=(\d+) z=(\d+)', l)
        fails[m.group(2)].add((int(m.group(3)), int(m.group(4)), int(m.group(5))))
tab = collections.Counter(); ftab = collections.Counter()
for l in open(sys.argv[3] if len(sys.argv)>3 else f'data/class2_{n}.g6'):
    s = l.strip()
    G = nx.from_graph6_bytes(s.encode())
    ec = nx.edge_connectivity(G)
    tri = sum(nx.triangles(G).values()) // 3
    key = (ec, 'tri' if tri else 'notri')
    tab[key] += 1
    if s in fails:
        ftab[key] += 1
        print('failgraph', s, 'edgeconn', ec, 'triangles', tri, 'bridges', list(nx.bridges(G)), 'fail_triples', len(fails[s]))
for k in sorted(tab): print('class', k, 'graphs', tab[k], 'KC-failing graphs', ftab[k])
