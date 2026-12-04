import networkx as nx, collections
from crit_fast import analyse
B = nx.Graph()
def blob(o):
    return [(o, o+2), (o, o+3), (o+1, o+2), (o+1, o+3), (o+2, o+3), (o, o+4), (o+1, o+4)]
B.add_edges_from(blob(0) + blob(5) + [(4, 9)])
r = analyse(B)
s4, s2 = set(r['Z4']), set(r['Z22'])
print('equal sets', s4 == s2)
c4 = collections.Counter(T for T,_ in s4); c2 = collections.Counter(T for T,_ in s2)
print('per-T counts equal', c4 == c2, 'numT', len(c4))
diffT = [T for T in c4 if {b for t,b in s4 if t==T} != {b for t,b in s2 if t==T}]
print('T with different beta-sets', len(diffT))
for T in diffT[:3]:
    print(bin(T), sorted({b for t,b in s4 if t==T})[:6], sorted({b for t,b in s2 if t==T})[:6])
