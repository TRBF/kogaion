"""Same certificate as patterns.py, but searching only for FAILURES:
a branch is pruned as soon as some Hamilton cycle has all its relations in the EXCLUDED set
(then that cycle is good for every completion of the branch). Exhaustive otherwise.
Output: number of unpruned leaves (closed consistent S with no good cycle) -- must be 0."""
import sys, itertools, time
from patterns import echelon_add, in_span

def run(n):
    V=list(range(n)); edges=list(itertools.combinations(V,2))
    rels=[]; relidx={}
    for e,f in itertools.combinations(edges,2):
        if set(e)&set(f): continue
        v=[0]*n; v[e[0]]+=1; v[e[1]]+=1; v[f[0]]-=1; v[f[1]]-=1
        relidx[frozenset([e,f])]=len(rels); rels.append(v)
    diffs=[]
    for i,j in itertools.combinations(V,2):
        v=[0]*n; v[i]=1; v[j]=-1; diffs.append(v)
    cm=[]
    for perm in itertools.permutations(V[1:]):
        if perm[0]>perm[-1]: continue
        cyc=(0,)+perm
        es=[tuple(sorted((cyc[i],cyc[(i+1)%n]))) for i in range(n)]
        m=0
        for e,f in itertools.combinations(es,2):
            k=relidx.get(frozenset([e,f]))
            if k is not None: m|=1<<k
        cm.append(m)
    R=len(rels); st={"nodes":0,"fail":[]}
    def dfs(i,basis,S,X):
        st["nodes"]+=1
        if any(m & ~X == 0 for m in cm):   # some cycle uses only excluded relations
            return
        while i<R and (S>>i)&1: i+=1
        if i==R:
            st["fail"].append(S); return
        nb=echelon_add(basis,rels[i])
        if not any(in_span(nb,d) for d in diffs):
            cl=0
            for k in range(R):
                if (S>>k)&1 or in_span(nb,rels[k]): cl|=1<<k
            if cl & X == 0:
                dfs(i+1,nb,cl,X)
        dfs(i+1,basis,S,X|(1<<i))
    t=time.time(); dfs(0,[],0,0)
    print(f"n={n}: relations={R} cycles={len(cm)} nodes={st['nodes']} failures={len(st['fail'])} time={time.time()-t:.1f}s", flush=True)
    for S in st["fail"][:5]: print("  FAIL", [rels[k] for k in range(R) if (S>>k)&1])
if __name__=="__main__":
    for n in map(int,sys.argv[1:]): run(n)
