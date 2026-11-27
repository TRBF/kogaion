# Negative-control: scramble certificate bases by random Kempe swaps, then compare the
# Covering-Lemma component count with the explicit component count in Q_d for all triples.
import sys,itertools,random
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from common import *
from explicit_lift import lift
def kempe(m,d,A,tau,rng):
    N=1<<m; a,b=rng.sample(range(d),2); y0=rng.randrange(N)
    # nb by colour
    seen={y0};st=[y0]
    pos={ (y,int(tau[y,i])):i for y in range(N) for i in range(d)}
    while st:
        y=st.pop()
        for c in (a,b):
            z=y^A[pos[(y,c)]]
            if z not in seen: seen.add(z);st.append(z)
    for y in seen:
        ia=pos[(y,a)]; ib=pos[(y,b)]; tau[y,ia]=b; tau[y,ib]=a
def formula(m,d,A,tau,S):
    N=1<<m; rA=f2rank(A)
    nb={}
    for y in range(N):
        for i in range(d): nb[(y,int(tau[y,i]))]=(y^A[i],i)
    pot=[-1]*N; tot=0
    for r in range(N):
        if pot[r]>=0: continue
        pot[r]=0;st=[r];labs=[]
        while st:
            y=st.pop()
            for c in S:
                z,i=nb[(y,c)]; lab=pot[y]^(1<<i)
                if pot[z]<0: pot[z]=lab;st.append(z)
                else: labs.append(lab^pot[z])
        tot+=2**(d-rA-f2rank(labs))
    return tot
rng=random.Random(7)
mism=0;tot=0;disc=0
for f in sys.argv[1:]:
    m,d,A,tau=load_cert(f)
    for trial in range(3):
        for _ in range(rng.choice([1,3,10,50])): kempe(m,d,A,tau,rng)
        assert check_base(m,d,A,tau)==[]
        col=lift(m,d,A,tau);N=1<<d;x=np.arange(N)
        part=np.empty((d,N),dtype=np.int64)
        for i in range(d): part[col[:,i].astype(np.int64),x]=x^(1<<i)
        for S in itertools.combinations(range(d),3):
            g=coo_matrix((np.ones(3*N),(np.concatenate([x]*3),np.concatenate([part[c] for c in S]))),shape=(N,N))
            k,_=connected_components(g,directed=False)
            fk=formula(m,d,A,tau,S); tot+=1; disc+=(k>1)
            if k!=fk: mism+=1; print('MISMATCH',f,S,k,fk)
print('triples compared',tot,'disconnected among them',disc,'mismatches',mism)
