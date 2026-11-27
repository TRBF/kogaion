import itertools, random
from functools import lru_cache
def maxnn(m, E):
    # brute force over matchings using nesting definition (small m)
    best=0
    edges=sorted(E)
    def nested(e,f): (a,b),(c,d)=e,f; return a<c<d<b or c<a<b<d
    def rec(i,used,cur):
        nonlocal best
        best=max(best,len(cur))
        for k in range(i,len(edges)):
            a,b=edges[k]
            if a in used or b in used: continue
            if any(nested((a,b),f) for f in cur): continue
            rec(k+1,used|{a,b},cur+[(a,b)])
    rec(0,frozenset(),[]); return best
for n in range(2,5):
    m=3*n-2; A=range(1,n); B=range(n,2*n); C=range(2*n,3*n-1)
    for t in range(30):
        red=set()
        for i,j in itertools.combinations(range(1,m+1),2):
            if i in A and (j in A or j in B): red.add((i,j))
            elif i in A and j in C and (t==0 or (t>1 and random.random()<.5)): red.add((i,j))
        blue=set(itertools.combinations(range(1,m+1),2))-red
        r,b=maxnn(m,red),maxnn(m,blue)
        assert r==n-1 and b==n-1,(n,t,r,b)
    print("ok",n)
