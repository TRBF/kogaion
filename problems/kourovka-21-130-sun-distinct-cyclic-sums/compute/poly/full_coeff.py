# Coefficient of prod x_i^{n-1} in P = V(x) * V(s), s_i = x_i + x_{i+1} (cyclic),
# V(y) = prod_{i<j} (y_j - y_i).  Uses the Lason/Karasev-Petrov coefficient formula
# with grid C_i = {0,...,n-1}: coeff = sum_{x in C^n} P(x) / prod_i phi'(x_i).
# Only permutations contribute (V(x)=0 otherwise).
import itertools, math, sys
from sympy import factorint
def perm_sign(p):
    p=list(p); s=1
    for i in range(len(p)):
        while p[i]!=i:
            j=p[i]; p[i],p[j]=p[j],p[i]; s=-s
    return s
def V(y):
    r=1
    for i in range(len(y)):
        for j in range(i+1,len(y)):
            r*=y[j]-y[i]
    return r
def coeff(n):
    from fractions import Fraction
    tot=0
    for p in itertools.permutations(range(n)):
        s=[p[i]+p[(i+1)%n] for i in range(n)]
        tot+=V(p)*V(s)
    den=1
    for k in range(n):
        den*=(-1)**(n-1-k)*math.factorial(k)*math.factorial(n-1-k)
    c=Fraction(tot,den); assert c.denominator==1
    return int(c)
for n in range(3,int(sys.argv[1])+1):
    c=coeff(n); print(n,c,factorint(c) if c else '-',flush=True)
