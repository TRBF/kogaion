# Independent verifier: lift a base colouring of Cay(F_2^m,A) to an explicit 1-factorization of Q_d
# (colour of edge {x, x+e_i} := C[L(x)][i], L(x)=XOR of A[i] over bits i of x) and check, by BFS in Q_d,
# that it is a 1-factorization and that every union of 3 colour classes is connected.
import sys,itertools
import numpy as np
f=open(sys.argv[1]); m,d=map(int,f.readline().split()[1::2]); A=list(map(int,f.readline().split()[1:]))
C=[list(map(int,f.readline().split())) for _ in range(1<<m)]
N=1<<d
# check base consistency
for y in range(1<<m):
    assert sorted(C[y])==list(range(d))
    for i in range(d): assert C[y][i]==C[y^A[i]][i]
x=np.arange(N,dtype=np.int64); L=np.zeros(N,dtype=np.int64)
for i in range(d): L^=np.where((x>>i)&1==1,A[i],0)
Carr=np.array(C)            # (2^m, d)
col=Carr[L]                 # col[x,i] colour of edge {x,x^e_i} seen from x
for i in range(d):          # consistency at both ends of each Q_d edge
    assert np.array_equal(col[:,i], col[x^(1<<i),i])
# nbr[x,c] = neighbour of x via colour c
inv=np.argsort(col,axis=1)  # inv[x,c] = direction i with col[x,i]=c
nbr=x[:,None]^(1<<inv)
bad=0
import scipy.sparse as sp, scipy.sparse.csgraph as cg
for S in itertools.combinations(range(d),3):
    rows=np.concatenate([x for _ in S]); cols=np.concatenate([nbr[:,c] for c in S])
    G=sp.coo_matrix((np.ones(len(rows),dtype=np.int8),(rows,cols)),shape=(N,N)).tocsr()
    nc,_=cg.connected_components(G,directed=False)
    if nc!=1: bad+=1
print(sys.argv[1],"m=",m,"d=",d,"valid 1-factorization of Q_d; disconnected triples:",bad)
