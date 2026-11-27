import random, sys
from ortho_test import *
def rand_ortho(N, rng):
    # hill-climb: psi permutation with psi(0)=0, maximize distinct s^psi(s)
    psi=[0]+rng.sample(range(1,N),N-1)
    def sc(p): return len(set(s^p[s] for s in range(N)))
    s=sc(psi)
    while s<N:
        i,j=rng.sample(range(1,N),2)
        psi[i],psi[j]=psi[j],psi[i]
        s2=sc(psi)
        if s2>=s or rng.random()<0.05: s=s2
        else: psi[i],psi[j]=psi[j],psi[i]
    return psi
if __name__=='__main__':
    N=int(sys.argv[1]); rng=random.Random(int(sys.argv[2]))
    from collections import Counter
    for t in range(int(sys.argv[3])):
        psi=rand_ortho(N,rng); assert is_ortho(psi,N)
        b=bad_with0(psi_square(psi,N),N)
        print(len(b), Counter(d for _,d in b).most_common(4), flush=True)
