import itertools
from math import comb

def stable_sets(n, k, s):
    """Direct from the AimPL definition: K subset of [n]={1..n}, |K|=k, s<=|i-j|<=n-s for all distinct i,j in K."""
    out = []
    # recursive generation with pruning (exact same predicate)
    def rec(start, cur):
        if len(cur) == k:
            out.append(tuple(cur)); return
        for x in range(start, n+1):
            if all(s <= abs(x-y) <= n-s for y in cur):
                rec(x+1, cur+[x])
    rec(1, [])
    return out

def brute_stable_sets(n,k,s):
    return [K for K in itertools.combinations(range(1,n+1),k)
            if all(s <= abs(i-j) <= n-s for i in K for j in K if i!=j)]
