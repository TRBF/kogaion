# DKSS/Arsovski-style multiplicative encoding for cyclic groups: a -> omega^a.
# n=5, unfixed: F(y) = V(y) * prod_{nonadjacent i<j} (y_j y_{j+1} - y_i y_{i+1}), deg 20 = 5*4.
# Coefficient of prod y_i^4 via the grid formula with C_i={0..4} (exact, Fractions).
import itertools, math
from fractions import Fraction
n=5
def V(y):
    r=1
    for i in range(len(y)):
        for j in range(i+1,len(y)): r*=y[j]-y[i]
    return r
NA=[(i,j) for i in range(n) for j in range(i+1,n) if (j-i)%n not in (1,n-1)]
tot=Fraction(0)
for p in itertools.permutations(range(n)):
    s=[p[i]*p[(i+1)%n] for i in range(n)]
    f=V(p)
    for i,j in NA: f*=s[j]-s[i]
    d=1
    for c in p: d*=(-1)**(n-1-c)*math.factorial(c)*math.factorial(n-1-c)
    tot+=Fraction(f,d)
print("multiplicative n=5 coefficient of prod y^4:",tot)
# brute force: bad 5-subsets in Z_m, m even (would force this coefficient to vanish over C)
def good(A,m):
    A=list(A); n=len(A)
    for perm in itertools.permutations(A[1:]):
        c=(A[0],)+perm
        s={(c[i]+c[(i+1)%n])%m for i in range(n)}
        if len(s)==n: return True
    return False
for m in range(6,17,2):
    bad=[A for A in itertools.combinations(range(m),5) if 0 in A and not good(A,m)]
    print("Z_%d bad 5-subsets containing 0:"%m,len(bad),bad[:2])
