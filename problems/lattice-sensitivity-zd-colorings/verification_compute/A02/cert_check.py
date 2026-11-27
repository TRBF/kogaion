"""Independent exact re-check of the small-r certificates (verifier, attempt 02).
Claim: no real poly P, deg<=D, P(0)=0, P(1)=1, 0<=P(j)<=1 for integers 0<=j<=d, when (D,d)=(4,>=11),(9,>=48).
Method: (D+1)-th divided difference on D+2 integer nodes kills deg<=D polys.
"""
from fractions import Fraction as Fr
import itertools, random

def weights(t):
    w=[]
    for j,tj in enumerate(t):
        p=Fr(1)
        for l,tl in enumerate(t):
            if l!=j: p*= (tj-tl)
        w.append(1/p)
    return w

def margin(t):
    w=weights(t)
    assert t[0]==0 and t[1]==1
    if w[1]<0: w=[-x for x in w]
    return w, w[1]+sum(x for x in w[2:] if x<0)

def poly_eval(c,x): return sum(ci*Fr(x)**i for i,ci in enumerate(c))

for D,t in [(4,(0,1,2,5,9,11)),(9,(0,1,2,6,12,19,28,36,42,46,48))]:
    assert len(t)==D+2 and len(set(t))==D+2
    w,m=margin(t)
    print("D=%d nodes %s"%(D,t)); print("  weights",[str(x) for x in w]); print("  sum w =",sum(w)," margin =",m, " >0:",m>0)
    # sanity: divided difference annihilates random deg<=D polys, and not x^{D+1}
    for _ in range(200):
        c=[Fr(random.randint(-50,50),random.randint(1,9)) for _ in range(D+1)]
        assert sum(wj*poly_eval(c,tj) for wj,tj in zip(w,t))==0
    assert sum(wj*Fr(tj)**(D+1) for wj,tj in zip(w,t))!=0
    # explicit hand margin for D=4
    if D==4: print("  hand check 1/320-1/378-1/4032 =",Fr(1,320)-Fr(1,378)-Fr(1,4032))

# exhaustive: smallest max-node certificate for D=4 (nodes in {0..N})
for D in (1,2,3,4):
    found=None
    for N in range(D+1,30):
        for rest in itertools.combinations(range(2,N),D-1):
            t=(0,1)+rest+(N,)
            if margin(t)[1]>0: found=(N,t);break
        if found: break
    print("D=%d: smallest top node with a positive divided-difference certificate: %s"%(D,found))
