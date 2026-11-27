import random,itertools,sys
d=int(sys.argv[2]);N=1<<d
random.seed(int(sys.argv[1]))
col={}
for u in range(N):
    for i in range(d):
        v=u^(1<<i)
        if u<v: col[(u,v)]=i
def nb(u,c):
    for i in range(d):
        v=u^(1<<i); e=(min(u,v),max(u,v))
        if col[e]==c: return v
def ncomp(cs):
    p=list(range(N))
    def f(x):
        while p[x]!=x: p[x]=p[p[x]]; x=p[x]
        return x
    for (a,b),c in col.items():
        if c in cs: p[f(a)]=f(b)
    return len({f(x) for x in range(N)})
def score(): return sum(ncomp(set(t))-1 for t in itertools.combinations(range(d),3))
def kempe(u,a,b):
    # swap colours a,b on the alternating cycle through u
    path=[];x=u;c=a
    while True:
        y=nb(x,c); e=(min(x,y),max(x,y)); path.append(e); x=y; c=b if c==a else a
        if x==u and c==a: break
    for e in path: col[e]=b if col[e]==a else a
    return path
s=score();T=1.0
for it in range(200000):
    u=random.randrange(N);a,b=random.sample(range(d),2)
    path=kempe(u,a,b); s2=score()
    if s2<=s or random.random()<pow(2.718,-(s2-s)/T): s=s2
    else: kempe(u,a,b)
    T=max(0.05,T*0.9999)
    if s==0:
        print("FOUND at it",it); print(sorted(col.items())); break
else: print("best",s)
