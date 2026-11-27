"""Twisted translation-invariant squares: L(u,w) = u + ell(w + mu*u) over GF(2^m), mu != 0,1,
Latin iff ell bijective and v -> mu^{-1} v + ell(v) bijective.  Invariant under
(u,w,c) -> (u+r, w+mu r, c+r), so test triples containing colour 0."""
import random, sys, itertools, math
from gf import GF
from latin_search import deficit
from latin_lift import is_latin
def build(F,ell,mu):
    N=F.q; return [[u ^ ell[w ^ F.mul(mu,u)] for w in range(N)] for u in range(N)]
def ok(F,ell,mu):
    N=F.q; im=F.inv(mu)
    return sorted(ell)==list(range(N)) and sorted(F.mul(im,v)^ell[v] for v in range(N))==list(range(N))
def bad(F,L,stop=None):
    N=F.q; b=[]
    for x,y in itertools.combinations(range(1,N),2):
        d=deficit(L,N,{0,x,y})
        if d:
            b.append(((0,x,y),d))
            if stop and len(b)>=stop: break
    return b
def rand_ell(F,mu,rng):
    N=F.q; im=F.inv(mu)
    ell=rng.sample(range(N),N)
    sc=lambda e: len(set(F.mul(im,v)^e[v] for v in range(N)))
    s=sc(ell)
    while s<N:
        i,j=rng.sample(range(N),2); ell[i],ell[j]=ell[j],ell[i]; s2=sc(ell)
        if s2>=s or rng.random()<0.03: s=s2
        else: ell[i],ell[j]=ell[j],ell[i]
    return ell
if __name__=='__main__':
    m=int(sys.argv[1]); F=GF(m); rng=random.Random(int(sys.argv[2])); N=F.q
    from collections import Counter
    for t in range(int(sys.argv[3])):
        mu=rng.randrange(2,N); ell=rand_ell(F,mu,rng); assert ok(F,ell,mu)
        L=build(F,ell,mu); assert is_latin(L,N)
        b=bad(F,L); print('mu',mu,'nbad',len(b),Counter(d for _,d in b).most_common(3),flush=True)
        if not b: print('GOOD ell',ell,'mu',mu)
