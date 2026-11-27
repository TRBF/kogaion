"""Verify a quotient certificate via the Lift Criterion (Lemma 1 of the attempt):
lift of colour set T is connected  <=>  quotient Gamma_T connected and the cycle voltages
(sum of e_j over the cycle's edges, j = edge direction) span H = ker(pi), dim n - rank(g).
Independent of qsearch.c (different code path: union-find + explicit fundamental cycles)."""
import sys, itertools
from verify_lift import load
def gf2rank(vecs):
    basis={}; r=0
    for v in vecs:
        while v:
            h=v.bit_length()-1
            if h in basis: v^=basis[h]
            else: basis[h]=v; r+=1; break
    return r
def main(fn):
    k,n,g,col=load(fn); V=1<<k
    for t in range(V):
        assert sorted(col[t])==list(range(n))
        for j in range(n): assert g[j]!=0 and col[t][j]==col[t^g[j]][j]
    rg=gf2rank(list(g)); assert rg==k, 'generators must span F_2^k'
    dimH=n-k
    # edge list: (t, t^g_j, j) once per undirected edge
    edges=[(t,t^g[j],j,col[t][j]) for t in range(V) for j in range(n) if t<(t^g[j])]
    bad=0
    for T in itertools.combinations(range(n),3):
        Ts=set(T); E=[e for e in edges if e[3] in Ts]
        # spanning forest via BFS with potentials
        adj=[[] for _ in range(V)]
        for (a,b,j,c) in E: adj[a].append((b,j)); adj[b].append((a,j))
        pot=[None]*V; pot[0]=0; st=[0]
        while st:
            x=st.pop()
            for y,j in adj[x]:
                if pot[y] is None: pot[y]=pot[x]^(1<<j); st.append(y)
        if any(p is None for p in pot): bad+=1; continue
        vol=[pot[a]^pot[b]^(1<<j) for (a,b,j,c) in E]
        if gf2rank(vol)!=dimH: bad+=1
    print(fn,'n=',n,'k=',k,'quotient consistent; disconnected lifted triples:',bad)
if __name__=="__main__":
    for f in sys.argv[1:]: main(f)
