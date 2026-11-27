"""Search cyclic orderings of {0..n-1} that are good in Z_m for ALL odd m >= n (m up to 2n+1 suffices,
since for m >= 2n-2 integer sums in [1,2n-3] can't wrap)."""
import itertools, sys
def good(order, m):
    n=len(order); s={(order[i]+order[(i+1)%n])%m for i in range(n)}
    return len(s)==n
def ok_all(order):
    n=len(order)
    return all(good(order,m) for m in range(n|1, 2*n+2, 2) if m>=n)
for n in range(4, 11, 2):
    sols=[]
    for p in itertools.permutations(range(1,n)):
        o=(0,)+p
        if ok_all(o): sols.append(o)
    print(n, len(sols), sols[:8])
