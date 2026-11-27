"""Independent V2 check of attempts/01-huang-reduction.md, following the construction step by step.
Colouring: F on Z^d, +1 red / -1 blue; specified on a finite box, red outside.
"""
import numpy as np, itertools, math, sys
rng = np.random.default_rng(int(sys.argv[1]) if len(sys.argv)>1 else 1)

class Col:
    def __init__(s, lo, arr): s.lo=np.array(lo); s.arr=arr  # arr indexed by x-lo
    def __call__(s, x):
        i = np.asarray(x)-s.lo
        if np.any(i<0) or np.any(i>=s.arr.shape): return 1
        return int(s.arr[tuple(i)])
    def reflect(s, i):  # x_i -> -x_i
        lo=s.lo.copy(); hi=s.lo[i]+s.arr.shape[i]-1
        lo[i]=-hi; return Col(lo, np.flip(s.arr, axis=i).copy())

def wht(v):  # v length 2^d, index bits = z ; returns hat g(S) unnormalised * 2^d
    v=v.astype(np.int64).copy(); h=1; n=len(v)
    while h<n:
        v=v.reshape(-1,2,h); a=v[:,0,:].copy(); b=v[:,1,:].copy()
        v[:,0,:]=a+b; v[:,1,:]=a-b; v=v.reshape(n); h*=2
    return v

def sens_lattice(F, y):
    d=len(y); c=F(y); s=0
    for j in range(d):
        for e in (1,-1):
            z=list(y); z[j]+=e
            if F(z)!=c: s+=1
    return s

def global_s(F):
    d=F.arr.ndim; pad=np.pad(F.arr,1,constant_values=1); best=0
    for ax in range(d):
        pass
    tot=np.zeros(pad.shape,dtype=np.int64)
    for ax in range(d):
        for e in (1,-1):
            sh=np.roll(pad,e,axis=ax)
            # neutralise wraparound: wrapped entries come from the pad (=+1) layer anyway; outer layer compare to +1 outside
            sl=[slice(None)]*d; sl[ax]=0 if e==1 else -1
            sh[tuple(sl)]=1
            tot+= (sh!=pad)
    return int(tot.max())

def run(F, b, stats):
    d=len(b)
    # Step 0: reflect
    for i in range(d):
        if b[i]<0: F=F.reflect(i); b=list(b); b[i]=-b[i]
    assert F([0]*d)==1 and all(F([b[i] if j==i else 0 for j in range(d)])==-1 for i in range(d))
    # Step 1
    Gv=np.array([F([b[i]*((z>>i)&1) for i in range(d)]) for z in range(2**d)])
    co=wht(Gv)
    D=max(bin(S).count('1') for S in range(2**d) if co[S]!=0)
    stats['degG_ok'] &= (D>=math.sqrt(d/2)-1e-9)
    stats['minD_ratio']=min(stats['minD_ratio'], D/math.sqrt(d))
    Ss=[S for S in range(2**d) if co[S]!=0 and bin(S).count('1')==D]
    for S in Ss:
        Sl=[i for i in range(d) if S>>i&1]; Sc=[i for i in range(d) if not S>>i&1]
        # Step 2 identity check
        def cornerdiff(a):
            return sum((-1)**(len(Sl)-len(U))*F([a[j]+(b[j] if j in U else 0) for j in range(d)])
                       for r in range(len(Sl)+1) for U in itertools.combinations(Sl,r))
        tot=0; wa=None
        for w in itertools.product((0,1),repeat=len(Sc)):
            a=[0]*d
            for j,wj in zip(Sc,w): a[j]=wj*b[j]
            cd=cornerdiff(a); tot+=cd
            if cd!=0 and wa is None: wa=a
        assert (-1)**len(Sl)*tot==co[S], "Step2 identity fails"
        assert wa is not None
        a=wa
        def unitdiff(x):
            return sum((-1)**(len(Sl)-len(U))*F([x[j]+(1 if j in U else 0) for j in range(d)])
                       for r in range(len(Sl)+1) for U in itertools.combinations(Sl,r))
        # L1 telescoping identity check
        s_t=0; xs=None
        for t in itertools.product(*[range(b[i]) for i in Sl]):
            x=list(a)
            for i,ti in zip(Sl,t): x[i]+=ti
            u=unitdiff(x); s_t+=u
            if u!=0 and xs is None: xs=x
        assert s_t==cornerdiff(a), "telescoping fails"
        assert xs is not None, "no unit cube found"
        x=xs
        # Step 3: full degree of g
        m=len(Sl)
        gv=np.array([F([x[j]+((u>>Sl.index(j))&1 if j in Sl else 0) for j in range(d)]) for u in range(2**m)])
        gco=wht(gv); assert gco[2**m-1]!=0, "g not full degree"
        # Step 4: Huang
        sg=0; bu=0
        for u in range(2**m):
            su=sum(gv[u]!=gv[u^(1<<k)] for k in range(m))
            if su>sg: sg,bu=su,u
        assert sg>=math.sqrt(m)-1e-9, "Huang fails?!"
        # Step 5: transfer
        y=[x[j]+((bu>>Sl.index(j))&1 if j in Sl else 0) for j in range(d)]
        assert sens_lattice(F,y)>=sg, "transfer fails"
        stats['checked']+=1
    sC=global_s(F)
    assert sC>=math.sqrt(D)-1e-9, "global s < sqrt(degG)"
    stats['min_s_minus']=min(stats['min_s_minus'], sC-math.sqrt(D))
    return sC, D

def make(d, kind):
    b=[int(rng.integers(1,5))*int(rng.choice([-1,1])) for _ in range(d)]
    lo=[min(0,bi)-1 for bi in b]; hi=[max(0,bi)+1 for bi in b]
    shape=tuple(h-l+1 for l,h in zip(lo,hi))
    grids=np.meshgrid(*[np.arange(l,h+1) for l,h in zip(lo,hi)],indexing='ij')
    if kind=='random':
        arr=rng.choice([1,-1],size=shape)
    elif kind=='halfspace':  # union of half-spaces x_i beyond b_i  (OR)
        blue=np.zeros(shape,bool)
        for i,bi in enumerate(b): blue|= (grids[i]>=bi) if bi>0 else (grids[i]<=bi)
        arr=np.where(blue,-1,1)
    elif kind=='boppana':  # f(z) with z_i = [x_i hits a random set T_i containing b_i, not 0]
        k=int(rng.integers(1,4)); # composite: blocks; f = OR of ANDs-like random DNF with f(0)=0,f(e_i)=1
        Z=[]
        for i,bi in enumerate(b):
            vals=np.arange(lo[i],hi[i]+1); T=set([bi])|set(v for v in vals if v!=0 and rng.random()<0.3)
            Z.append(np.isin(grids[i],list(T)))
        # Rubinstein-like: groups; blue iff some group has exactly one or all
        perm=rng.permutation(d); g=max(1,int(rng.integers(1,d+1)))
        groups=[perm[j::g] for j in range(g)]
        blue=np.zeros(shape,bool)
        for grp in groups:
            cnt=sum(Z[i].astype(int) for i in grp)
            blue|= (cnt==1) | ((cnt==len(grp))&(len(grp)>1)&(rng.random()<0.5))
        arr=np.where(blue,-1,1)
    elif kind=='sparse':
        arr=np.where(rng.random(shape)<0.05,-1,1)
    elif kind=='smooth':  # threshold of random linear-ish function
        w=rng.normal(size=d); th=rng.normal()
        arr=np.where(sum(w[i]*grids[i] for i in range(d))>th,-1,1)
    arr=arr.astype(np.int8)
    F=Col(lo,arr)
    F.arr[tuple(-l for l in lo)]=1
    for i,bi in enumerate(b):
        idx=[-l for l in lo]; idx[i]+=bi; F.arr[tuple(idx)]=-1
    return F,b

stats=dict(degG_ok=True,checked=0,minD_ratio=9,min_s_minus=99)
N=int(sys.argv[2]) if len(sys.argv)>2 else 200
res={}
for d in range(2,7):
    for kind in ['random','halfspace','boppana','sparse','smooth']:
        reps = N if d<=4 else N//4
        for _ in range(reps):
            F,b=make(d,kind)
            sC,D=run(F,b,stats)
            key=(d,kind); r=res.setdefault(key,[99,0,99])
            r[0]=min(r[0],sC); r[1]+=1; r[2]=min(r[2],D)
for k,v in sorted(res.items()): print(k,'trials',v[1],'min s(C)',v[0],'min degG',v[2])
print(stats)
