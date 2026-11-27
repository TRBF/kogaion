import itertools
def dist(x,n):
    x%=n; return min(x,n-x)
def canon(S,k):
    """canonical rep of S under units a mod n and complement"""
    n=4*k+1; full=set(range(1,2*k+1)); best=None
    for a in range(1,(n+1)//2):
        from math import gcd
        if gcd(a,n)!=1: continue
        T=frozenset(dist(a*s,n) for s in S)
        for U in (T, frozenset(full-T)):
            t=tuple(sorted(U))
            if best is None or t<best: best=t
    return best
def orbits(k):
    reps={}
    for S in itertools.combinations(range(1,2*k+1),k):
        c=canon(S,k); reps[c]=reps.get(c,0)+1
    return reps
def xp_edges(k,S):
    n=4*k+1; Sb=set(range(1,2*k+1))-set(S); E=[]
    # vertex (x,layer) -> index x + n*(layer-1)
    for x in range(n):
        for d in sorted(S): E.append((x,(x+d)%n))
        for d in sorted(Sb): E.append((n+x,n+(x+d)%n))
        E.append((x,n+x))
    return E
