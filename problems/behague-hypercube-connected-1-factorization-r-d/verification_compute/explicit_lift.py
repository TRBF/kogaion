# Explicit lift to Q_d; checks 1-factorization and connectivity of triples (all or random sample).
import sys,itertools,random
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from common import *
def lift(m,d,A,tau):
    N=1<<d
    L=np.zeros(N,dtype=np.int64)
    for i in range(d):
        L[1<<i:1<<(i+1)]=L[:1<<i]^A[i]
    col=np.empty((N,d),dtype=np.int8)
    for i in range(d): col[:,i]=tau[L,i]
    return col
def check(path,nsample=None,seed=1):
    m,d,A,tau=load_cert(path)
    col=lift(m,d,A,tau); N=1<<d; x=np.arange(N,dtype=np.int64)
    # each colour class perfect matching: at each vertex colours distinct (permutation of 0..d-1),
    # and colour of {x,x^e_i} same from both ends
    srt=np.sort(col,axis=1)
    assert (srt==np.arange(d,dtype=np.int8)).all(), 'not proper'
    for i in range(d): assert (col[:,i]==col[x^(1<<i),i]).all(),'inconsistent'
    # partner arrays
    part=np.empty((d,N),dtype=np.int32)
    for i in range(d):
        c=col[:,i].astype(np.int64)
    for i in range(d):
        c=col[:,i].astype(np.int64)
        part[c,x]=x^(1<<i)
    triples=list(itertools.combinations(range(d),3))
    if nsample and nsample<len(triples):
        random.seed(seed); triples=random.sample(triples,nsample)
    bad=0
    for S in triples:
        rows=np.concatenate([x]*3); cols=np.concatenate([part[c] for c in S])
        g=coo_matrix((np.ones(3*N,dtype=np.int8),(rows,cols)),shape=(N,N))
        k,_=connected_components(g,directed=False)
        if k!=1: bad+=1; print('  disconnected',S,k,flush=True)
    return d,len(triples),bad
if __name__=='__main__':
    ns=int(sys.argv[1])
    for p in sys.argv[2:]:
        d,nt,bad=check(p,ns if ns>0 else None)
        print(p.split('/')[-1],'d',d,'triples checked',nt,'disconnected',bad,flush=True)
