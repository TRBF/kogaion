# m = 3 mod 4, A={0..m-2}: ordering = [0..k-1] + perm of window [k..k+w-1] + swapped pairs for rest
import itertools
def ok(order, m):
    n=len(order); s={(order[i]+order[(i+1)%n])%m for i in range(n)}; return len(s)==n
def build(m,k,w,P):
    L=m-1; rest=L-k-w
    if rest<0 or rest%2: return None
    o=list(range(k))+[k+p for p in P]
    s=k+w
    for j in range(rest//2): o+= [s+2*j+1, s+2*j]
    return o
# record for each (k-offset relative to (m-1)/2, w, P) the set of m that work
from collections import defaultdict
good=defaultdict(set)
Ms=[m for m in range(11,60,4)]
for m in Ms:
    h=(m-1)//2
    for dk in range(-4,3):
        k=h+dk
        for w in [1,3,5]:
            for P in itertools.permutations(range(w)):
                o=build(m,k,w,P)
                if o and ok(o,m): good[(dk,w,P)].add(m)
uni=[key for key,v in good.items() if v==set(Ms)]
print(len(uni), uni[:10])
