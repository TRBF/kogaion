import itertools, sympy
def good_count(A, add):
    A=list(A); a0=A[0]; cnt=0
    for perm in itertools.permutations(A[1:]):
        if perm[0] > perm[-1]: continue
        cyc=(a0,)+perm; n=len(cyc)
        s={add(cyc[i],cyc[(i+1)%n]) for i in range(n)}
        if len(s)==n: cnt+=1
    return cnt
zm=lambda m:(lambda a,b:(a+b)%m)
print("Z7-pt", good_count([0,1,2,3,4,5],zm(7)))
print("Z9-{4,7}", good_count([0,1,2,3,5,6,8],zm(9)))
z33=lambda a,b:((a[0]+b[0])%3,(a[1]+b[1])%3)
print("Z3^2-pt", good_count([(i,j) for i in range(3) for j in range(3) if (i,j)!=(2,2)],z33))
print("Z9", good_count(list(range(9)),zm(9)))
print("Z5", good_count(list(range(5)),zm(5)))
for c in [520,476,16756,17042,1104264,2270792,137176976,229104212,30955393332,571397289503,11098103614834,57741547347212,2675124111304469,381117960294483071,190765329572954914]:
    print(c, sympy.factorint(c))
print((-190765329572954914)%11)
# AP family check
def C(n):
    c=[0,2,3,1]; N=4
    while N<n:
        c=[x+1 for x in c]; n2=N+2
        # insert 0 into edge {2,n2-2}, n2-1 into edge {1,n2-3}
        for (u,v,w) in [(2,n2-2,0),(1,n2-3,n2-1)]:
            L=len(c)
            for i in range(L):
                if {c[i],c[(i+1)%L]}=={u,v}:
                    c=c[:i+1]+[w]+c[i+1:]; break
            else: raise Exception
        N=n2
    return c
print(C(10))
bad=0
for n in range(4,80,2):
    c=C(n); assert sorted(c)==list(range(n))
    for m in range(n+1,3*n+3,2):
        s={(c[i]+c[(i+1)%n])%m for i in range(n)}
        if len(s)!=n: bad+=1
print("AP bad",bad)
