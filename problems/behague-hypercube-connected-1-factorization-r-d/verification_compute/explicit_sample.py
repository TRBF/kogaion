# Memory-lean explicit lift check for large d on a random sample of triples.
import sys,itertools,random
import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components
from common import *
m,d,A,tau=load_cert(sys.argv[1]); ns=int(sys.argv[2]); seed=int(sys.argv[3]) if len(sys.argv)>3 else 5
N=1<<d
L=np.zeros(N,dtype=np.int32)
for i in range(d): L[1<<i:1<<(i+1)]=L[:1<<i]^A[i]
col=np.empty((N,d),dtype=np.int8)
for i in range(d): col[:,i]=tau[L,i]
del L
x=np.arange(N,dtype=np.int32)
# 1-factorization check
for i in range(d): assert (col[:,i]==col[x^np.int32(1<<i),i]).all()
assert (np.sort(col,axis=1)==np.arange(d,dtype=np.int8)).all()
print('d',d,'lift is a 1-factorization (proper, consistent)',flush=True)
rng=random.Random(seed); trip=rng.sample(list(itertools.combinations(range(d),3)),ns)
indptr=np.arange(0,3*N+1,3,dtype=np.int64); data=np.ones(3*N,dtype=np.int8)
bad=0
for S in trip:
    nbr=np.empty((N,3),dtype=np.int32)
    for j,c in enumerate(S):
        dirn=np.argmax(col==c,axis=1).astype(np.int32)
        nbr[:,j]=x^(np.int32(1)<<dirn)
    g=csr_matrix((data,nbr.ravel(),indptr),shape=(N,N))
    k,_=connected_components(g,directed=False)
    del g,nbr
    bad+=(k!=1); print(' ',S,'components',k,flush=True)
print('d',d,'sampled triples',ns,'disconnected',bad)
