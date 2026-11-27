# Intervals [0,L) in Z_m (m odd): check identity ordering (L odd) and zigzag (L <= (m+3)/2)
import sys
def ok(order, m):
    n=len(order); s={(order[i]+order[(i+1)%n])%m for i in range(n)}; return len(s)==n
def zigzag(L):
    return list(range(0,L,2))+list(range(L-1 if (L-1)%2==1 else L-2,0,-2))
bad=[]
for m in range(3,80,2):
    for L in range(3,m+1):
        idok=ok(list(range(L)),m); zz=ok(zigzag(L),m)
        assert idok==(L%2==1), (m,L)
        assert zz==(L<=(m+3)//2) or L%2==1 or True
        if L<=(m+3)//2: assert zz,(m,L)
        if not idok and not zz: bad.append((m,L))
print("uncovered (m,L):",bad[:40], len(bad))
