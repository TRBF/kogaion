"""Independent verifier: expand a quotient certificate to the full 1-factorization of Q_n
and check (1) it is a 1-factorization, (2) every 3 colour classes have connected union.
Uses scipy connected_components on the full Q_n (feasible for n <= ~20)."""
import sys, itertools, numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
def load(fn):
    L=[l.split() for l in open(fn) if l.strip() and not l.startswith('FAIL')]
    k=int(L[0][1]); n=int(L[0][3]); g=list(map(int,L[1][1:]))
    col=np.array([list(map(int,r)) for r in L[2:2+(1<<k)]])
    return k,n,g,col
def main(fn):
    k,n,g,col=load(fn); N=1<<n
    # quotient consistency
    for t in range(1<<k):
        assert sorted(col[t])==list(range(n))
        for j in range(n): assert col[t][j]==col[t^g[j]][j]
    x=np.arange(N,dtype=np.int64)
    t=np.zeros(N,dtype=np.int64)
    for j in range(n): t^=((x>>j)&1)*g[j]
    U=[];W=[];C=[]
    for j in range(n):
        m=((x>>j)&1)==0
        u=x[m]; U.append(u); W.append(u^(1<<j)); C.append(col[t[m],j])
    U=np.concatenate(U);W=np.concatenate(W);C=np.concatenate(C)
    # 1-factorization check: each vertex has each colour exactly once
    cnt=np.zeros((N,n),dtype=np.int32)
    np.add.at(cnt,(U,C),1); np.add.at(cnt,(W,C),1)
    assert (cnt==1).all(), 'not a 1-factorization'
    bad=0
    for T in itertools.combinations(range(n),3):
        m=np.isin(C,T)
        A=coo_matrix((np.ones(m.sum()),(U[m],W[m])),shape=(N,N))
        nc,_=connected_components(A,directed=False)
        if nc!=1: bad+=1
    print(fn,'n=',n,'1-factorization OK; disconnected triples:',bad,'of',len(list(itertools.combinations(range(n),3))))
if __name__=="__main__":
    for f in sys.argv[1:]: main(f)
