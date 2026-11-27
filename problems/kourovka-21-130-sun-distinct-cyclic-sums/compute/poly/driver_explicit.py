"""Exact coefficients for explicitly listed exponent vectors (same method as driver.py).
usage: driver_explicit.py MODE n 't1,t2,...' ['t1,...' ...]"""
import sys, subprocess, math
from concurrent.futures import ThreadPoolExecutor
from sympy import nextprime, factorint
from sympy.ntheory.modular import crt
mode=sys.argv[1]; n=int(sys.argv[2]); TS=[tuple(int(a) for a in s.split(',')) for s in sys.argv[3:]]
cap = n-1 if mode=='cyc' else n-2; m = n if mode=='cyc' else n-1
npairs = n*(n-3)//2 if mode!='path0' else (n-2)*(n-3)//2
logb = m*math.log2(n) + (m*(m-1)//2)*math.log2(cap) + npairs*math.log2(2*cap+2)
nprimes=int((logb+2)//60)+2; primes=[]; p=2**61
while len(primes)<nprimes: p=nextprime(p); primes.append(p)
jobs=[(ts,q) for ts in TS for q in primes]
def one(job):
    ts,q=job
    return int(subprocess.check_output(['./coeffmod',mode,str(n),str(q)]+[str(x) for x in ts]))
with ThreadPoolExecutor(16) as ex: R=list(ex.map(one,jobs))
for k,ts in enumerate(TS):
    rs=R[k*nprimes:(k+1)*nprimes]; v,M=crt(primes,rs); v=int(v); M=int(M)
    if v>M//2: v-=M
    print(mode,n,ts,v,dict(factorint(v, limit=10**7)) if v else 0, "mod11:",v%11,flush=True)
