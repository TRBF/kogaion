import itertools,random
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from common import *
from explicit_lift import lift
from lemma_crosscheck import kempe, formula
rng=random.Random(11)
tot=mism=disc=0; hist={}
for (m,d) in [(3,5),(4,6),(4,7),(4,8),(5,8),(5,9),(5,10),(4,10),(6,12)]:
  for trial in range(4):
    # random distinct nonzero A (allow non-odd weight and non-spanning cases)
    A=rng.sample(range(1,1<<m),d) if d<(1<<m) else None
    tau=np.tile(np.arange(d),(1<<m,1))
    for _ in range(rng.choice([0,2,20,500])): kempe(m,d,A,tau,rng)
    assert check_base(m,d,A,tau)==[]
    col=lift(m,d,A,tau);N=1<<d;x=np.arange(N)
    part=np.empty((d,N),dtype=np.int64)
    for i in range(d): part[col[:,i].astype(np.int64),x]=x^(1<<i)
    for S in itertools.combinations(range(d),3):
        g=coo_matrix((np.ones(3*N),(np.concatenate([x]*3),np.concatenate([part[c] for c in S]))),shape=(N,N))
        k,_=connected_components(g,directed=False)
        fk=formula(m,d,A,tau,S); tot+=1; disc+=(k>1); hist[k]=hist.get(k,0)+1
        if k!=fk: mism+=1; print('MISMATCH',m,d,A,S,k,fk)
print('triples compared',tot,'disconnected',disc,'mismatches',mism,'component-count histogram',sorted(hist.items()))
