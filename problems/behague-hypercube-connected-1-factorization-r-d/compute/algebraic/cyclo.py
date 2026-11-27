import itertools, sys
from gf import GF
from ortho_test import *
m=int(sys.argv[1]); e=int(sys.argv[2])  # Lambda = subgroup of index e in GF^*
F=GF(m); N=F.q; n1=N-1
assert n1 % e == 0
cls=lambda s: F.log[s] % e   # cyclotomic class index
found=0; tested=0
for alphas in itertools.product(range(1,N), repeat=e):
    psi=[0]*N
    for s in range(1,N): psi[s]=F.mul(alphas[cls(s)], s)
    if not is_ortho(psi,N): continue
    if all(a==alphas[0] for a in alphas): continue  # linear
    tested+=1
    L=psi_square(psi,N)
    b=bad_with0(L,N,stop=1)
    if not b:
        found+=1
        if found<=5: print('GOOD', alphas, psi)
print('m',m,'e',e,'nonlinear orthos tested',tested,'good',found)
