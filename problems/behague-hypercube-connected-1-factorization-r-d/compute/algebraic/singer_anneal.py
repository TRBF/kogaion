import random, sys, itertools, math
from gf import GF
from singer import build, latin_ok
from latin_search import deficit
def run(m, seed, iters):
    F=GF(m); N=F.q; rng=random.Random(seed)
    reps=[(0,1,c) for c in range(2,N)]+[(1,b,c) for b,c in itertools.combinations(range(2,N),2)]
    kappa=rng.randrange(1,N)
    g=[None]+rng.sample([v for v in range(N) if v!=kappa],N-1)
    def score(g):
        vals=[F.mul(z,g[z]) for z in range(1,N)]
        pen=(N-1)-len(set(vals))
        if pen: return 1000*pen, None
        f0=[v for v in range(N) if v not in set(vals)][0]
        f=[f0]+vals
        L=build(F,f,kappa)
        return sum(deficit(L,N,set(T)) for T in reps), f
    s,f=score(g); T=2.0
    for it in range(iters):
        i,j=rng.sample(range(1,N),2); g[i],g[j]=g[j],g[i]
        s2,f2=score(g)
        if s2<=s or rng.random()<math.exp(-(s2-s)/T): s,f=s2,f2
        else: g[i],g[j]=g[j],g[i]
        T=max(0.2,T*0.995)
        if s==0: return f,kappa,it
    return None,s,iters
if __name__=='__main__':
    m=int(sys.argv[1])
    for seed in range(int(sys.argv[2])):
        f,k,it=run(m,seed,int(sys.argv[3]))
        print(m,seed,'f',f,'kappa',k,'it',it,flush=True)
