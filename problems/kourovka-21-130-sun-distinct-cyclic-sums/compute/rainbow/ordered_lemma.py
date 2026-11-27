# Test Theorem A (ordered-embedding lemma) and corollaries.
import random, itertools
def okG(order, mods):
    n=len(order); s={tuple((x+y)%m for x,y,m in zip(order[i],order[(i+1)%n],mods)) for i in range(n)}; return len(s)==n
def zigzag_from_keys(A,key):
    xs=sorted(A,key=key); n=len(xs)
    assert len({key(a) for a in A})==n
    return xs[0::2]+xs[1::2][::-1]
random.seed(1)
# (1) 2-proper GAPs: A subset of {x + sum k_j d_j : 0<=k_j<L_j}, with 2-properness checked by brute force
def two_proper(ds,Ls,mods):
    for ms in itertools.product(*[range(-2*(L-1),2*(L-1)+1) for L in Ls]):
        if any(ms) and all(sum(m*d[c] for m,d in zip(ms,ds))%mods[c]==0 for c in range(len(mods))): return False
    return True
cnt=0;fails=0
for trial in range(3000):
    mods=random.choice([(31,),(101,),(9,27),(15,45),(3,81),(7,49),(25,25)])
    r=random.choice([1,2]); ds=[tuple(random.randrange(m) for m in mods) for _ in range(r)]
    Ls=[random.randint(2,6) for _ in range(r)]
    if not two_proper(ds,Ls,mods): continue
    x=tuple(random.randrange(m) for m in mods)
    pts={}
    for ks in itertools.product(*[range(L) for L in Ls]):
        g=tuple((x[c]+sum(k*d[c] for k,d in zip(ks,ds)))%mods[c] for c in range(len(mods)))
        pts[g]=ks
    if len(pts)<3: continue
    A=random.sample(list(pts),random.randint(3,len(pts)))
    o=zigzag_from_keys(A,lambda a:pts[a]); cnt+=1
    if not okG(o,mods): fails+=1
print("GAP test:",cnt,"sets, failures",fails)
# (2) Bohr/character corollary: G=Z_{m1}x..., A with 0 in A, all nonzero differences of order > 4^(n-1)
from math import gcd
def order(g,mods):
    o=1
    for x,m in zip(g,mods): o=o*(m//gcd(x,m))//gcd(o,m//gcd(x,m))
    return o
def dist(v): v=v%1; return min(v,1-v)
cnt=fails=0
for trial in range(300):
    mods=random.choice([(67,),(257,),(1031,),(67,71),(257,263),(73,79*3)])
    n=random.choice([3,4,5])
    A=[tuple([0]*len(mods))]+[tuple(random.randrange(m) for m in mods) for _ in range(n-1)]
    if len(set(A))<n: continue
    if any(order(tuple((a[c]-b[c])%mods[c] for c in range(len(mods))),mods)<=4**(n-1) for a in A for b in A if a!=b): continue
    # Bohr set of characters chi_t(g)=sum t_c g_c/m_c
    Lam=[t for t in itertools.product(*[range(m) for m in mods]) if all(dist(sum(tc*ac/mc for tc,ac,mc in zip(t,a,mods)))<0.25 for a in A)] if mods[0]*(mods[1] if len(mods)>1 else 1)<70000 else None
    if Lam is None: continue
    # pick a separating list of characters greedily
    chosen=[]
    def key(a): return tuple(((sum(tc*ac/mc for tc,ac,mc in zip(t,a,mods))+0.5)%1)-0.5 for t in chosen)
    for t in Lam:
        if len({key(a) for a in A})==n: break
        if any(t): chosen.append(t)
    assert len({key(a) for a in A})==n, "characters in Bohr set fail to separate"
    o=zigzag_from_keys(A,key); cnt+=1
    if not okG(o,mods): fails+=1
print("Bohr-character test:",cnt,"sets, failures",fails)
