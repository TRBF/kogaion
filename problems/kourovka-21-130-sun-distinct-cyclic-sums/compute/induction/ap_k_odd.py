"""n = 2k, k odd: find X-path, Y-path on {0..k-1} with S_X disjoint-union (S_Y+1) = {1..2k-2},
endpoints x1+y1=k-2, x2+y2=k."""
import itertools
def paths(k):
    for p in itertools.permutations(range(k)):
        yield p
for k in [3,5,7]:
    P=list(paths(k)); sol=[]
    sums={p:[p[i]+p[i+1] for i in range(k-1)] for p in P}
    for X in P:
        sx=sums[X]
        if len(set(sx))<k-1: continue
        for Y in P:
            sy=[s+1 for s in sums[Y]]
            if sorted(sx+sy)!=list(range(1,2*k-1)): continue
            if X[0]+Y[0]==k-2 and X[-1]+Y[-1]==k: sol.append((X,Y))
    print(k,len(sol)); 
    for s in sol[:15]: print("  ",s)
