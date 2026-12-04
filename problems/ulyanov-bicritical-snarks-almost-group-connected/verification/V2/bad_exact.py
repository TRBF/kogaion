import sys, itertools, numpy as np, networkx as nx, random
sys.argv=[sys.argv[0],'0']
exec(open('/Users/charlesdelort/kogaion/problems/ulyanov-bicritical-snarks-almost-group-connected/verification/V2/bad_check.py').read().split("n=int(sys.argv[1])")[0])
exec("def exact_resolve"+open('/Users/charlesdelort/kogaion/problems/ulyanov-bicritical-snarks-almost-group-connected/verification/V2/bad_check.py').read().split("def exact_resolve")[1])
D='/Users/charlesdelort/kogaion/problems/ulyanov-bicritical-snarks-almost-group-connected/verification/V2/'
for l in open(D+'g5_18.g6','rb'):
    G=nx.convert_node_labels_to_integers(nx.from_graph6_bytes(l.strip()))
    if colourable(G) or nx.edge_connectivity(G)<3: continue
    n=18; E=list(G.edges()); rnd=random.Random(0)
    ev=np.array([(1<<u)|(1<<v) for u,v in E],dtype=np.int64); good=np.zeros(2**n,bool)
    for t in range(3000):
        for (u,v) in E: G[u][v]['w']=rnd.random()
        Tr=nx.minimum_spanning_tree(G,weight='w'); trs=set(j for j,(u,v) in enumerate(E) if Tr.has_edge(u,v))
        co=[j for j in range(len(E)) if j not in trs]; base=0
        for j in trs: base^=int(ev[j])
        sub=np.zeros(2**len(co),dtype=np.int64)
        for i,j in enumerate(co): sub[1<<i:1<<(i+1)]=sub[:1<<i]^ev[j]
        good[sub^base]=True
    even=np.array([bin(i).count('1')%2==0 for i in range(2**n)])
    unc=[int(x) for x in np.nonzero(even&~good)[0]]
    r=exact_resolve(G,unc)
    bad=[T for T in unc if not r[T]]
    print(l.strip().decode(), 'uncovered',len(unc),'truly bad',len(bad), [sorted(v for v in range(n) if T>>v&1) for T in bad[:6]], flush=True)
