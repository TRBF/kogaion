# Independent check of Bad(G)={∅} via random spanning trees + all cotree subsets (sound lower bound on good sets).
import sys, itertools, random, numpy as np, networkx as nx
from pysat.solvers import Cadical153
D='/Users/charlesdelort/kogaion/problems/ulyanov-bicritical-snarks-almost-group-connected/verification/V2/'
def colourable(H):
    E=list(H.edges()); S=Cadical153(); var=lambda j,a:3*j+a+1
    for j in range(len(E)): S.add_clause([var(j,a) for a in range(3)])
    idx={}
    for j,(u,v) in enumerate(E): idx.setdefault(u,[]).append(j); idx.setdefault(v,[]).append(j)
    for L in idx.values():
        for j,k in itertools.combinations(L,2):
            for a in range(3): S.add_clause([-var(j,a),-var(k,a)])
    r=S.solve(); S.delete(); return r
def bad_upper(G, trees=4000, seed=0):
    rnd=random.Random(seed); n=G.number_of_nodes(); E=list(G.edges())
    ev=np.array([(1<<u)|(1<<v) for u,v in E],dtype=np.int64)
    good=np.zeros(2**n,bool)
    for t in range(trees):
        for (u,v) in E: G[u][v]['w']=rnd.random()
        Tr=nx.minimum_spanning_tree(G,weight='w')
        tr=[j for j,(u,v) in enumerate(E) if Tr.has_edge(u,v)]
        co=[j for j in range(len(E)) if j not in set(tr)]
        base=0
        for j in tr: base^=int(ev[j])
        k=len(co); sub=np.zeros(2**k,dtype=np.int64)
        for i,j in enumerate(co):
            sub[1<<i:1<<(i+1)]=sub[:1<<i]^ev[j]
        good[sub^base]=True
        if t%200==199:
            even=np.array([bin(i).count('1')%2==0 for i in range(2**n)]) if t==199 else even
            nb=int((even & ~good).sum())
            if nb==1 and not good[0]: return t+1, 'Bad={∅}'
    nb=np.nonzero(even & ~good)[0]
    return trees, f'uncovered {len(nb)}'
n=int(sys.argv[1])
gs=[nx.from_graph6_bytes(l.strip()) for l in open(D+(f'g5_{n}.g6' if n>=18 else f'cub{n}.g6'),'rb')]
if n==10: gs=[nx.petersen_graph()]
for G in gs:
    G=nx.convert_node_labels_to_integers(G)
    if colourable(G): continue
    if nx.edge_connectivity(G)<3: continue
    bic=all(colourable(G.subgraph([w for w in G if w not in p])) for p in itertools.combinations(G,2))
    print(n, nx.to_graph6_bytes(G,header=False).strip().decode(), 'bicritical' if bic else 'non-bic', bad_upper(G), flush=True)

def exact_resolve(G, Ts):
    # For each T, enumerate the coset H0 + cycle space exactly and test connectivity.
    n=G.number_of_nodes(); E=list(G.edges()); m=len(E)
    Tr=nx.minimum_spanning_tree(G); tr=set(j for j,(u,v) in enumerate(E) if Tr.has_edge(u,v))
    co=[j for j in range(m) if j not in tr]
    # fundamental cycles as edge masks
    cyc=[]
    for j in co:
        u,v=E[j]; p=nx.shortest_path(Tr,u,v); mask=1<<j
        for a,b in zip(p,p[1:]):
            k=next(i for i,(x,y) in enumerate(E) if {x,y}=={a,b}); mask^=1<<k
        cyc.append(mask)
    space=[0]
    for c in cyc: space+= [s^c for s in space]
    res={}
    for T in Ts:
        # H0 inside tree: tree join for T
        Tset={v for v in range(n) if T>>v&1}; H0=0
        R=set(Tset); T2=Tr.copy()
        while T2.number_of_nodes()>1:
            l=next(v for v in T2 if T2.degree(v)==1); p=next(iter(T2[l]))
            if l in R:
                k=next(i for i,(x,y) in enumerate(E) if {x,y}=={l,p}); H0^=1<<k; R^={l,p}
            T2.remove_node(l)
        found=False
        for s in space:
            H=H0^s; par=list(range(n))
            def f(x):
                while par[x]!=x: par[x]=par[par[x]]; x=par[x]
                return x
            comps=n
            for j in range(m):
                if H>>j&1:
                    a,b=f(E[j][0]),f(E[j][1])
                    if a!=b: par[a]=b; comps-=1
            if comps==1: found=True; break
        res[T]=found
    return res
