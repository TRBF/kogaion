import sys, itertools, math
from sympy import factorint
from coeffs import *
n=int(sys.argv[1]); mode=sys.argv[2]
if mode=='fixed0':
    F=make_cyc_fixed0(n); m=n-1; D=n*n-3*n+1; cap=n-2
else:
    F=make_cyc_reduced(n); m=n; D=n*(n-2); cap=n-1
# enumerate exponent vectors with entries<=cap summing to D; deficits sum to m*cap-D
defi=m*cap-D
seen={}
from math import gcd
g=0
res=[]
for d in itertools.product(range(defi+1),repeat=m):
    if sum(d)!=defi: continue
    ts=tuple(cap-di for di in d)
    c=coeff(F,ts)
    g=gcd(g,c)
    res.append((ts,c))
    print(ts,c,factorint(c) if c else 0,flush=True)
print("gcd",g,factorint(g) if g else 0)
