# Independent brute-force check of L0.8 criterion (both groups) on small cubic graphs.
import sys, itertools, numpy as np, networkx as nx
D='/Users/charlesdelort/kogaion/problems/ulyanov-bicritical-snarks-almost-group-connected/verification/V2/'
def brute(G, grp):
    n=G.number_of_nodes(); E=list(G.edges()); m=len(E)
    codes=set()
    # iterate in chunks over first k edges
    allf=np.array(list(itertools.product([1,2,3],repeat=min(m,10))),dtype=np.int64)
    rest=m-allf.shape[1]
    for tail in itertools.product([1,2,3],repeat=rest):
        F=np.concatenate([allf, np.tile(np.array(tail,dtype=np.int64),(allf.shape[0],1))],axis=1) if rest else allf
        B=np.zeros((F.shape[0],n),dtype=np.int64)
        for j,(u,v) in enumerate(E):
            if grp=='Z22':
                B[:,u]^=F[:,j]; B[:,v]^=F[:,j]
            else:
                B[:,u]+=F[:,j]; B[:,v]-=F[:,j]
        if grp=='Z4': B%=4
        c=(B*(4**np.arange(n))).sum(1)
        codes.update(np.unique(c).tolist())
    return codes
def crit(G, grp):
    n=G.number_of_nodes(); E=list(G.edges()); m=len(E); eps=1 if grp=='Z4' else 0
    betas=np.arange(2**n)
    pc=np.array([bin(i).count('1')&1 for i in range(2**n)])
    codes=set()
    for mask in range(2**m):
        H=[E[j] for j in range(m) if mask>>j&1]
        g=nx.Graph(); g.add_nodes_from(range(n)); g.add_edges_from(H)
        T=[v for v in range(n) if g.degree(v)%2]
        ok=np.ones(2**n,bool)
        for K in nx.connected_components(g):
            km=sum(1<<v for v in K); tk=sum(1 for v in K if v in T)
            rhs=(len(K)-eps*(tk//2))%2
            ok&= pc[betas&km]==rhs
        for be in betas[ok]:
            b=[ (1 if v in T else 0)+2*((int(be)>>v)&1) for v in range(n)]
            # encode: Z22: t + 2*beta with 1=(1,0),2=(0,1),3=(1,1) ; Z4 binary digits; both same int
            codes.add(sum(b[v]*4**v for v in range(n)))
    return codes
graphs=[]
for n in [4,6,8]:
    graphs+= [nx.from_graph6_bytes(l.strip()) for l in open(D+f'cub{n}.g6','rb')]
graphs.append(nx.petersen_graph())
for G in graphs:
    G=nx.convert_node_labels_to_integers(G)
    for grp in ['Z22','Z4']:
        a=brute(G,grp); c=crit(G,grp)
        print(G.number_of_nodes(), grp, len(a), len(c), a==c, flush=True)
