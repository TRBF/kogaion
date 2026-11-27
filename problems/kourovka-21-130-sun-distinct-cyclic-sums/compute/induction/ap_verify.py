"""Verify explicit AP orderings of {0..n-1}:
 n odd : natural 0,1,...,n-1
 n even: recursive C_4 = (0,2,3,1); C_{N+2} from C_N: add 1 to all labels, insert 0 between 2 and n-2,
         insert n-1 between 1 and n-3 (n = N+2).
Checks: good in Z_m for ALL odd m with n <= m <= 2n+1 (larger m: no wrap possible), and the integer
invariants E={2..2n-4}, O={n-3,n+1}, edges {0,n-2},{1,n-1} for even n."""
def insert_between(cyc, a, b, x):
    n=len(cyc)
    for i in range(n):
        u,v=cyc[i],cyc[(i+1)%n]
        if {u,v}=={a,b}:
            return cyc[:i+1]+[x]+cyc[i+1:]
    raise ValueError("edge not present")
def even_cycle(n):
    c=[0,2,3,1]; N=4
    while N<n:
        nn=N+2
        c=[x+1 for x in c]
        c=insert_between(c,2,nn-2,0)
        c=insert_between(c,1,nn-3,nn-1)
        N=nn
    return c
def sums(c): n=len(c); return [c[i]+c[(i+1)%n] for i in range(n)]
def good(c,m): return len({s%m for s in sums(c)})==len(c)
bad=0
for n in range(3,121):
    c=list(range(n)) if n%2 else even_cycle(n)
    assert sorted(c)==list(range(n))
    if n%2==0:
        s=sums(c); E=sorted(x for x in s if x%2==0); O=sorted(x for x in s if x%2)
        assert E==list(range(2,2*n-3,2)) and O==[n-3,n+1], (n,E,O)
        es={frozenset((c[i],c[(i+1)%n])) for i in range(n)}
        assert frozenset((0,n-2)) in es and frozenset((1,n-1)) in es
    for m in range(n if n%2 else n+1, 2*n+3, 2):
        if not good(c,m): bad+=1; print("FAIL",n,m)
print("AP check done, failures:",bad); print("n=10:",even_cycle(10), sums(even_cycle(10)))
