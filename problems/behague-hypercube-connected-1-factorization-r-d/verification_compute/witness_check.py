# Explicit check of edge-colouring dicts {(u,v):c} on Q_d: 1-factorization + all triples connected (union-find).
import ast,itertools,sys,random
def check(col,d):
    N=1<<d
    E={(min(u,u^(1<<i)),max(u,u^(1<<i))) for u in range(N) for i in range(d)}
    assert set(col)==E and len(col)==len(E)
    assert set(col.values())==set(range(d))
    deg=[[0]*d for _ in range(N)]
    for (u,v),c in col.items(): deg[u][c]+=1; deg[v][c]+=1
    assert all(r==[1]*d for r in deg)
    bad=0
    for S in itertools.combinations(range(d),3):
        par=list(range(N))
        def f(a):
            while par[a]!=a: par[a]=par[par[a]]; a=par[a]
            return a
        k=N
        for (u,v),c in col.items():
            if c in S:
                a,b=f(u),f(v)
                if a!=b: par[a]=b; k-=1
        bad+=(k!=1)
    return bad
def find_q4():
    # random proper colourings via random greedy + restarts
    d=4;N=16
    rng=random.Random(0)
    edges=[(u,u^(1<<i)) for u in range(N) for i in range(d) if u<u^(1<<i)]
    for t in range(200000):
        col={};used=[set() for _ in range(N)];ok=True
        es=edges[:];rng.shuffle(es)
        for (u,v) in es:
            av=[c for c in range(d) if c not in used[u] and c not in used[v]]
            if not av: ok=False;break
            c=rng.choice(av);col[(u,v)]=c;used[u].add(c);used[v].add(c)
        if ok and check(col,d)==0: return col
if __name__=='__main__':
    q4=find_q4(); print('Q4 witness found:',q4 is not None); print(sorted(q4.items()))
    # d=3: directional factorization
    q3={(min(u,u^(1<<i)),max(u,u^(1<<i))):i for u in range(8) for i in range(3)}
    print('d=3 directional: bad triples',check(q3,3))
    print('d=4 found witness: bad triples',check(q4,4))
    for f in sys.argv[1:]:
        col=dict(ast.literal_eval(open(f).read())); d=max(col.values())+1
        print(f.split('/')[-1],'d',d,'bad triples',check(col,d),flush=True)
