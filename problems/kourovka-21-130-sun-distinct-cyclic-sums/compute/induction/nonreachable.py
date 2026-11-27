r"""A is 'insertion-reachable' iff some good cycle C of A has a vertex x (neighbours u,w) with u+w not in S(C)
(then C - x is a good cycle of A\{x} and C arises from it by inserting x).
List all non-reachable A (up to translation: assume 0 in A) in small odd groups, n = 4..8."""
import itertools, sys
from insertion_stats import make_group
def reachable(A, add):
    A=list(A); n=len(A)
    for perm in itertools.permutations(A[1:]):
        if perm[0]>perm[-1]: continue
        c=(A[0],)+perm
        s=[add[c[i]][c[(i+1)%n]] for i in range(n)]
        S=set(s)
        if len(S)<n: continue
        for i in range(n):
            if add[c[i-1]][c[(i+1)%n]] not in S: return True
    return False
for mods in [(9,),(11,),(13,),(15,),(3,3),(17,)]:
    els,add=make_group(mods); N=len(els); zero=els.index(tuple(0 for _ in mods))
    for n in range(4,min(9,N)):
        bad=[]
        for B in itertools.combinations([i for i in range(N) if i!=zero], n-1):
            A=(zero,)+B
            if not reachable(A,add): bad.append([els[a] for a in A])
        print(mods, n, "non-reachable (containing 0):", len(bad), [tuple(x[0] if len(x)==1 else x for x in b) for b in bad[:6]], flush=True)
