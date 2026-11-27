import itertools,sys,random
sys.setrecursionlimit(100000)
def graph(k,S):
    n=4*k+1; Sb=set(range(1,2*k+1))-set(S); E=set()
    for x in range(n):
        for d in S: E.add(tuple(sorted(((x,1),((x+d)%n,1)))))
        for d in Sb: E.add(tuple(sorted(((x,2),((x+d)%n,2)))))
        E.add(((x,1),(x,2)))
    return list(E)
def colourable(E,D,limit=2_000_000):
    inc={}
    for i,(u,v) in enumerate(E): inc.setdefault(u,[]).append(i); inc.setdefault(v,[]).append(i)
    used={v:set() for v in inc}; col=[None]*len(E); cnt=[0]
    def avail(i): u,v=E[i]; return [c for c in range(D) if c not in used[u] and c not in used[v]]
    def rec(m):
        cnt[0]+=1
        if cnt[0]>limit: raise TimeoutError
        if m==len(E): return True
        best=None;ba=None
        for i in range(len(E)):
            if col[i] is None:
                a=avail(i)
                if best is None or len(a)<len(ba): best,ba=i,a
                if len(a)<=1: break
        u,v=E[best]
        for c in ba:
            col[best]=c; used[u].add(c); used[v].add(c)
            if rec(m+1): return True
            col[best]=None; used[u].discard(c); used[v].discard(c)
        return False
    # symmetry: fix colours at one vertex
    v0=next(iter(inc))
    for c,i in enumerate(inc[v0]):
        col[i]=c; u,v=E[i]; used[u].add(c); used[v].add(c)
    return rec(len(inc[v0]))
for k in map(int,sys.argv[1:]):
    n=4*k+1; res={}
    for S in itertools.combinations(range(1,2*k+1),k):
        E=graph(k,S)
        try: r=colourable(E,2*k+1)
        except TimeoutError: r='TIMEOUT'
        res[S]=r
    bad=[S for S,r in res.items() if r is not True]
    print(k,n,len(res),'non-class1-or-timeout:',[(S,res[S]) for S in bad],flush=True)
