"""Check of the dual chain on random 0/1 colourings of a box [-B,B]^d: deg(g) <= max unit mixed order
over the sub-box spanned (telescoping), and deg(g) <= (max axis-sensitivity inside the box)^2 (Huang+telescoping)."""
import itertools, random
import numpy as np
def run(d,B,trials,p):
    bad=0
    for _ in range(trials):
        shape=(2*B+1,)*d
        # low-complexity colouring: union of a few random axis slabs (small r) or random
        if random.random()<0.5:
            C=(np.random.rand(*shape)<p).astype(int)
        else:
            C=np.zeros(shape,int); 
            for _ in range(random.randint(1,4)):
                i=random.randrange(d); lo=random.randint(-B,B); hi=random.randint(lo,B)
                sl=[slice(None)]*d; sl[i]=slice(lo+B,hi+B+1); C[tuple(sl)]^=1
        val=lambda x: C[tuple(xi+B for xi in x)]
        t=[random.choice([v for v in range(-B,B+1) if v!=0]) for _ in range(d)]
        # deg g via Mobius
        degg=0
        for T in itertools.chain.from_iterable(itertools.combinations(range(d),k) for k in range(d+1)):
            c=0
            for k in range(len(T)+1):
                for U in itertools.combinations(T,k):
                    x=[0]*d
                    for i in U: x[i]=t[i]
                    c+=(-1)**(len(T)-k)*val(x)
            if c!=0: degg=max(degg,len(T))
        # unit mixed order and axis sensitivity over box spanned by 0 and t (need x, x+1_S inside)
        lo=[min(0,ti) for ti in t]; hi=[max(0,ti) for ti in t]
        D=0
        for x in itertools.product(*[range(lo[i],hi[i]) if hi[i]>lo[i] else [lo[i]] for i in range(d)]):
            for k in range(D+1,d+1):
                for S in itertools.combinations(range(d),k):
                    c=0
                    for kk in range(k+1):
                        for U in itertools.combinations(S,kk):
                            y=list(x)
                            for i in U: y[i]+=1
                            c+=(-1)**(k-kk)*val(y)
                    if c!=0: D=max(D,k)
        r=0
        for x in itertools.product(*[range(-B,B+1)]*d):
            rx=0
            for i in range(d):
                if any(0<=x[i]+s+B<=2*B and val(x[:i]+(x[i]+s,)+x[i+1:])!=val(x) for s in (-1,1)): rx+=1
            r=max(r,rx)
        if degg> D: bad+=1; print("telescoping fail",t)
        if D> r*r: bad+=1; print("huang fail")
    return bad
random.seed(1); np.random.seed(1)
print("fails:",run(3,2,150,0.3),run(4,2,60,0.2))
