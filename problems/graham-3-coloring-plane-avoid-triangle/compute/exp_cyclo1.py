import sys, numpy as np, time
from cyclo import *
# isosceles z = zeta^a and z = 1+zeta^a etc
for n in [5,7,8,9,10,12,14,15,16,18,20,24]:
    phi,M,emb=setup(n)
    for a in range(1, n//2+1):
        z = zeta_pow(n,M,phi,a)
        sh, zc = shape(n,z)
        res=[]
        for m in [2,3,4,5,6]:
            if m**phi>200000: break
            t=time.time(); st,N = periodic_test(n,z,m,timeout=30)
            res.append(f'm={m}:{st}')
            if st=='SAT': break
        print(n,'z=zeta^%d'%a,'shape',np.round(sh,4),res,flush=True)
