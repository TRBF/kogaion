# Coefficient extraction for polynomials encoding the cyclic (and path) problem.
# coeff of prod x_i^{t_i} in F (deg F = sum t_i) equals
#   sum_{x in C_1 x ... x C_n} F(x) / prod_i phi_i'(x_i),  C_i = {0..t_i},
#   phi_i'(c) = prod_{d in C_i, d != c} (c-d)   (Lason 2010; Karasev-Petrov 2012).
# All F below contain V(x) as a factor, so only injective x contribute.
import itertools, math
from fractions import Fraction
from functools import reduce

def phid(c,t):  # phi'(c) for C={0..t}
    return (-1)**(t-c)*math.factorial(c)*math.factorial(t-c)

def injective(ts, used=()):
    # enumerate injective tuples x with x_i in {0..t_i}
    k=len(used)
    if k==len(ts):
        yield used; return
    for v in range(ts[k]+1):
        if v not in used:
            yield from injective(ts, used+(v,))

def coeff(F, ts):
    tot=Fraction(0)
    for x in injective(tuple(ts)):
        f=F(x)
        if f:
            d=1
            for xi,ti in zip(x,ts): d*=phid(xi,ti)
            tot+=Fraction(f,d)
    assert tot.denominator==1
    return int(tot)

def Vprod(y):
    r=1
    for i in range(len(y)):
        for j in range(i+1,len(y)):
            r*=y[j]-y[i]
    return r

def nonadj_pairs(n):
    return [(i,j) for i in range(n) for j in range(i+1,n) if (j-i)%n not in (1,n-1)]

def make_cyc_reduced(n):
    """P'(x) = V(x) * prod_{i<j, i,j nonadjacent in C_n} (s_j - s_i), s_i=x_i+x_{i+1}. deg n(n-2)."""
    NA=nonadj_pairs(n)
    def F(x):
        s=[x[i]+x[(i+1)%n] for i in range(n)]
        r=Vprod(x)
        if r==0: return 0
        for i,j in NA: r*=s[j]-s[i]
        return r
    return F

def make_cyc_fixed0(n):
    """Q(x_2..x_n) = V(x_2..x_n) * prod_{nonadj}(s_j-s_i) with x_1 := 0.  deg n^2-3n+1."""
    NA=nonadj_pairs(n)
    def F(y):
        x=(0,)+tuple(y)
        s=[x[i]+x[(i+1)%n] for i in range(n)]
        r=Vprod(y)
        if r==0: return 0
        for i,j in NA: r*=s[j]-s[i]
        return r
    return F
