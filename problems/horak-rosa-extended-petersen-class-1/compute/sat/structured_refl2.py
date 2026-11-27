# reflection-equivariant colourings c(sigma e)=pi(c(e)), sigma: x->-x, pi involution with f fixed colours (f odd)
import sys,time
from structured import equiv
from xp_common import orbits
ks=list(map(int,sys.argv[1:]))
for k in ks:
    n=4*k+1; D=2*k+1; summ={}
    for S in sorted(orbits(k)):
        sig=lambda v:(v//n)*n+((-(v%n))%n)
        res={}
        for f in range(1,D+1,2):
            pi=list(range(f))+[c+1 if (c-f)%2==0 else c-1 for c in range(f,D)]
            res[f]=equiv(k,S,sig,pi)
        print(k,S,res,flush=True)
