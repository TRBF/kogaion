# V3 independent CFSG order enumeration of nonabelian simple groups of order < 40000 (own code).
from math import gcd, factorial, prod
B=40000
def isprime(p): return p>1 and all(p%d for d in range(2,int(p**.5)+1))
Q=[q for q in range(2,300) if any(isprime(p) and p**e==q for p in range(2,q+1) for e in range(1,10))]
S=set()
for n in range(5,10):
    if factorial(n)//2<B: S.add((factorial(n)//2,'A%d'%n))
for n in range(2,6):
    for q in Q:
        o=q**(n*(n-1)//2)*prod(q**i-1 for i in range(2,n+1))//gcd(n,q-1)
        if o<B and (n,q) not in [(2,2),(2,3)]: S.add((o,'L%d(%d)'%(n,q)))
        o=q**(n*(n-1)//2)*prod(q**i-(-1)**i for i in range(2,n+1))//gcd(n,q+1)
        if n>=3 and o<B and (n,q)!=(3,2): S.add((o,'U%d(%d)'%(n,q)))
for m in range(2,4):
    for q in Q:
        o=q**(m*m)*prod(q**(2*i)-1 for i in range(1,m+1))//gcd(2,q-1)
        if o<B and (m,q)!=(2,2): S.add((o,'S%d(%d)'%(2*m,q)))
for q in Q:
    o=q**6*(q**6-1)*(q**2-1)
    if o<B and q>2: S.add((o,'G2(%d)'%q))
for q in [8,32]:
    o=q*q*(q*q+1)*(q-1)
    if o<B: S.add((o,'Sz(%d)'%q))
for q in [27]:
    o=q**3*(q**3+1)*(q-1)
    if o<B: S.add((o,'R(%d)'%q))
for nm,o in [('M11',7920),('M12',95040),('J1',175560)]:
    if o<B: S.add((o,nm))
# O_n^{+-}(q) for n>=7 and 3D4, F4, E's, 2F4(2)' all exceed 40000 (smallest: O7(3)? no: O8+(2)=174182400, 2F4(2)'=17971200, 3D4(2)=211341312)
for o,nm in sorted(S): print(o,nm)
