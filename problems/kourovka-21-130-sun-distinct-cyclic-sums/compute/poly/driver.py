"""Exact coefficients (via CRT over 61-bit primes) of monomials in the cyclic/path
polynomials, using ./coeffmod.  usage: driver.py MODE n [maxmonomials]
Prints each monomial's exact coefficient and its factorisation, then the gcd."""
import sys, subprocess, math, itertools, json
from concurrent.futures import ThreadPoolExecutor
from sympy import nextprime, factorint
from sympy.ntheory.modular import crt
mode=sys.argv[1]; n=int(sys.argv[2]); maxmon=int(sys.argv[3]) if len(sys.argv)>3 else 10**9
if mode=='cyc0': m=n-1; cap=n-2; D=n*n-3*n+1; npairs=n*(n-3)//2
elif mode=='cyc': m=n; cap=n-1; D=n*(n-2); npairs=n*(n-3)//2
elif mode=='path0': m=n-1; cap=n-2; D=(n-2)**2; npairs=(n-2)*(n-3)//2
defi=m*cap-D
# rigorous bound on |coeff|: (#grid points) * max|F|, phi' are nonzero integers
logb = m*math.log2(n) + (m*(m-1)//2)*math.log2(max(cap,1)) + npairs*math.log2(2*max(cap,1)+ (1 if mode!='cyc' else 0)+1)
nprimes = int((logb+2)//60)+2
primes=[]; p=2**61
while len(primes)<nprimes:
    p=nextprime(p); primes.append(p)
def mons():
    # deficit vectors: entries in 0..cap summing to defi; canonical up to nothing
    for d in itertools.product(range(min(defi,cap)+1),repeat=m):
        if sum(d)==defi: yield tuple(cap-x for x in d)
def run(ts):
    rs=[int(subprocess.check_output(['./coeffmod',mode,str(n),str(q)]+[str(x) for x in ts])) for q in primes]
    v,M=crt(primes,rs); v=int(v); M=int(M)
    if v>M//2: v-=M
    return ts,v
ML=list(itertools.islice(mons(),maxmon))
g=0; out=[]
with ThreadPoolExecutor(16) as ex:
    for ts,v in ex.map(run,ML):
        g=math.gcd(g,v); out.append((ts,v))
        print(ts,v,dict(factorint(v)) if v else 0,flush=True)
print("mode",mode,"n",n,"#monomials",len(ML),"gcd",g,dict(factorint(g)) if g else 0)
json.dump([[list(a),str(b)] for a,b in out],open(f"res_{mode}_{n}.json","w"))
