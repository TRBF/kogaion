# Verify Theorem B: explicit rainbow cyclic orderings of every interval {0,...,L-1} in Z_m, m odd, 3<=L<=m.
def ok(order, m):
    n=len(order); s={(order[i]+order[(i+1)%n])%m for i in range(n)}; return len(s)==n and sorted(order)==list(range(n))
def construct(m,L):
    if L%2==1: return list(range(L))                      # Case 1: L odd
    if L<=m-3:                                           # Case 2: L even, L<=m-3: swap h, h+1 (h=L/2)
        h=L//2; o=list(range(L)); o[h],o[h+1]=o[h+1],o[h]; return o
    assert L==m-1
    if m%4==1:                                           # Case 3: m=1 mod 4
        k=(m-1)//2; o=list(range(k))
        for j in range(k,m-1,2): o+=[j+1,j]
        return o
    if m==7: return [0,2,1,5,3,4]                        # Case 4a
    q=(m-7)//4; h=(m-1)//2; o=list(range(L))             # Case 4b: m=3 mod 4, m>=11
    for p in [2*j-1 for j in range(1,q+1)]+[h,m-3]:
        o[p],o[p+1]=o[p+1],o[p]
    return o
bad=0
for m in range(3,402,2):
    for L in range(3,m+1):
        if not ok(construct(m,L),m): bad+=1; print("FAIL",m,L)
print("checked all odd m<=401, 3<=L<=m; failures:",bad)
