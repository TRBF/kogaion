import sys, networkx as nx
sys.path.insert(0, __file__.rsplit('/',1)[0])
from v1brute import brute
from v1dfa import count_nonadmissible, Z4, Z22
from networkx.algorithms.isomorphism import GraphMatcher
reps=[]
for seed in range(3000):
    G=nx.random_regular_graph(3,10,seed=seed)
    if not nx.is_connected(G): continue
    if any(nx.is_isomorphic(G,H) for H in reps): continue
    reps.append(G)
# bridge graph
H=nx.Graph(); 
for off in (0,5):
    a,b,c,d,s=[off+i for i in range(5)]
    H.add_edges_from([(a,b),(a,c),(b,c),(b,d),(c,d),(a,s),(d,s)])
H.add_edge(4,9)
reps.append(H)
print('classes',len(reps), flush=True)
for i,G in enumerate(reps):
    G=nx.convert_node_labels_to_integers(G)
    for A in (Z22,Z4):
        bb=brute(G,A); d=count_nonadmissible(G,A)['nonadm_zero_sum']
        print(i, 'bridges',len(list(nx.bridges(G))), A,'brute',bb,'dfa',d, 'OK' if bb==d else 'MISMATCH', flush=True)
