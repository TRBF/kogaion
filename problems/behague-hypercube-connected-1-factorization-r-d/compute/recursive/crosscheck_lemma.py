# Cross-check of the Covering Lemma: for random base colourings of Cay(F_2^m,A), the number of
# components of the lifted 3-union in Q_d equals sum over components K of Gamma_S of 2^{(d-m)-rank_K},
# rank_K = rank of the label vectors of the cycles of K.  Compared against explicit BFS in Q_d.
import random,itertools,numpy as np,scipy.sparse as sp,scipy.sparse.csgraph as cg
def rank(vs):
    b=[];
    for v in vs:
        for x in b: v=min(v,v^x)
        if v: b.append(v)
    return len(b)
def trial(m,d,seed,nswaps):
    R=random.Random(seed); N=1<<m
    while True:
        A=R.sample([v for v in range(1,N) if bin(v).count('1')%2],d)
        if rank(A)==m: break
    C=[[i for i in range(d)] for y in range(N)]
    def nb(y,c): i=C[y].index(c); return y^A[i],i
    for _ in range(nswaps):
        y=R.randrange(N); a,b=R.sample(range(d),2); path=[]; x=y; c=a
        while True:
            z,i=nb(x,c); path.append((x,z,i)); x=z; c=b if c==a else a
            if x==y and c==a: break
        for (x,z,i) in path:
            nw=b if C[x][i]==a else a; C[x][i]=nw; C[z][i]=nw
    # predicted
    pred={}
    for S in itertools.combinations(range(d),3):
        seen={}; tot=0
        for s in range(N):
            if s in seen: continue
            seen[s]=0; st=[s]; comp=[s]
            while st:
                y=st.pop()
                for i in range(d):
                    if C[y][i] in S:
                        z=y^A[i]
                        if z not in seen: seen[z]=seen[y]^(1<<i); st.append(z); comp.append(z)
            vecs=[seen[y]^seen[y^A[i]]^(1<<i) for y in comp for i in range(d) if C[y][i] in S]
            tot+=2**((d-m)-rank(vecs))
        pred[S]=tot
    # explicit lift
    Nd=1<<d; x=np.arange(Nd); L=np.zeros(Nd,dtype=np.int64)
    for i in range(d): L^=np.where((x>>i)&1==1,A[i],0)
    col=np.array(C)[L]; inv=np.argsort(col,axis=1); nbr=x[:,None]^(1<<inv)
    mism=0
    for S in pred:
        rows=np.concatenate([x]*3); cols=np.concatenate([nbr[:,c] for c in S])
        G=sp.coo_matrix((np.ones(3*Nd),(rows,cols)),shape=(Nd,Nd)).tocsr()
        nc,_=cg.connected_components(G,directed=False)
        mism+= nc!=pred[S]
    return mism,len(pred),sum(v>1 for v in pred.values())
for (m,d,sw) in [(4,6,5),(4,7,20),(5,8,30),(5,9,60),(5,10,200),(6,11,100)]:
    for seed in range(3):
        print(m,d,sw,seed,"mismatches,triples,predicted-bad:",trial(m,d,seed,sw))
