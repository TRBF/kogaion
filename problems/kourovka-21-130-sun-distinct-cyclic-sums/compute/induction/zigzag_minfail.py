"""Smallest |A| for which no affine image of A in Z_p has a good sorted-zigzag ordering."""
import itertools
def zigzag(a): return a[0::2]+a[1::2][::-1]
def good(o,p): n=len(o); return len({(o[i]+o[(i+1)%n])%p for i in range(n)})==n
def zz_works(A,p):
    for lam in range(1,p):
        for t in range(p):
            if good(zigzag(sorted((lam*a+t)%p for a in A)),p): return True
    return False
for p in [11,13,17,19,23]:
    for n in range(3,p+1):
        ex=None
        for B in itertools.combinations(range(1,p),n-1):
            if not zz_works((0,)+B,p): ex=(0,)+B; break
        if ex: print(f"Z_{p}: smallest failing n = {n}, example {ex}"); break
