import random, sys, math, itertools
from gf import GF
from twisted import build, ok, bad, rand_ell
from latin_search import deficit
def score(F,ell,mu):
    N=F.q; im=F.inv(mu)
    pen=N-len(set(F.mul(im,v)^ell[v] for v in range(N)))
    if pen: return 1000*pen
    L=build(F,ell,mu)
    return sum(deficit(L,N,{0,x,y}) for x,y in itertools.combinations(range(1,N),2))
def run(m,seed,iters,mu=None):
    F=GF(m); N=F.q; rng=random.Random(seed)
    if mu is None: mu=rng.randrange(2,N)
    ell=rand_ell(F,mu,rng); s=score(F,ell,mu); T=1.0
    for it in range(iters):
        i,j=rng.sample(range(N),2); ell[i],ell[j]=ell[j],ell[i]
        s2=score(F,ell,mu)
        if s2<=s or rng.random()<math.exp(-(s2-s)/T): s=s2
        else: ell[i],ell[j]=ell[j],ell[i]
        T=max(0.15,T*0.995)
        if s==0: return ell,mu,it
    return None,mu,s
if __name__=='__main__':
    m=int(sys.argv[1])
    for seed in range(int(sys.argv[2])):
        print(m,seed,run(m,seed,int(sys.argv[3])),flush=True)
