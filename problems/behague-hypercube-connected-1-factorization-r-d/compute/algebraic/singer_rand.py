import random, sys
from gf import GF
from singer import build, latin_ok, nbad
def rand_f(F, rng):
    N=F.q
    while True:
        kappa=rng.randrange(1,N)
        tg=[v for v in range(N) if v!=kappa]; rng.shuffle(tg)
        g=[None]+tg  # g[z] for z=1..N-1
        def sc(g): return len(set(F.mul(z,g[z]) for z in range(1,N)))
        s=sc(g); it=0
        while s<N-1 and it<20000:
            i,j=rng.sample(range(1,N),2); g[i],g[j]=g[j],g[i]; s2=sc(g)
            if s2>=s or rng.random()<0.02: s=s2
            else: g[i],g[j]=g[j],g[i]
            it+=1
        if s<N-1: continue
        vals=set(F.mul(z,g[z]) for z in range(1,N)); f0=[v for v in range(N) if v not in vals][0]
        f=[f0]+[F.mul(z,g[z]) for z in range(1,N)]
        if latin_ok(F,f,kappa): return f,kappa
if __name__=='__main__':
    m=int(sys.argv[1]); F=GF(m); rng=random.Random(int(sys.argv[2])); tot=int(sys.argv[3]); good=0
    for t in range(tot):
        f,k=rand_f(F,rng); b=nbad(F,build(F,f,k))
        if b==0: good+=1; print('GOOD',f,k,flush=True)
    print('m',m,'good',good,'of',tot)
