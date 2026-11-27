"""n=2k. Find path P on a transversal V of pairs {x,2k-1-x}, with distinct sums in [k-1,2k-2],
endpoints u,v, such that sums(P) = [k-1,2k-2] \ {2k-1-|u-v|}. Then P + reflected P' + 2 joins works."""
import itertools
def find(k, maxsol=5):
    n=2*k; sols=[]
    for choice in itertools.product([0,1],repeat=k):
        V=[x if c==0 else n-1-x for x,c in zip(range(k),choice)]
        for p in itertools.permutations(V):
            if p[0]>p[-1]: continue
            s=[p[i]+p[i+1] for i in range(k-1)]
            d=abs(p[0]-p[-1])
            if sorted(s)==sorted(set(range(k-1,2*k-1))-{2*k-1-d}) :
                sols.append(p)
                if len(sols)>=maxsol: return sols
    return sols
for k in range(2,9):
    print(k, find(k))
