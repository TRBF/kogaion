import networkx as nx, collections, sys
from crit_fast import analyse
def check(G, name):
    r = analyse(G)
    s4 = collections.defaultdict(set); s2 = collections.defaultdict(set)
    for T,b in r['Z4']: s4[T].add(b)
    for T,b in r['Z22']: s2[T].add(b)
    Ts = set(s4)|set(s2)
    bad = 0; nontriv = 0
    for T in Ts:
        A, B = s4[T], s2[T]
        if len(A) != len(B): bad += 1; continue
        if not A: continue
        a0 = min(A)
        ok = any({x ^ g for x in B} == A for g in {a0 ^ y for y in B})
        if not ok: bad += 1
        if A != B: nontriv += 1
    print(name, 'nT', len(Ts), 'non-translate T', bad, 'T with A!=B', nontriv, 'tot', len(r['Z4']), len(r['Z22']), flush=True)
B = nx.Graph()
def blob(o):
    return [(o, o+2), (o, o+3), (o+1, o+2), (o+1, o+3), (o+2, o+3), (o, o+4), (o+1, o+4)]
B.add_edges_from(blob(0) + blob(5) + [(4, 9)])
check(B, 'bridge10')
# 2-edge-cut graphs: two pieces each K4 with an edge removed... build from 'dumbbell' variants
import random
for s in range(200):
    G = nx.random_regular_graph(3, 10, seed=1000+s)
    if nx.is_connected(G) and nx.edge_connectivity(G) <= 2:
        check(G, 'r10ec2_%d' % s)
# Petersen and its 2-pair-removed variants not cubic; skip
