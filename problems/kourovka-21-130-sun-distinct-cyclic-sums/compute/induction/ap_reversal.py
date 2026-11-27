"""For even n: natural order 0..n-1 with one segment reversed (2-opt). Which (i,j) work for all odd m>=n?"""
def good(o,m):
    n=len(o); return len({(o[i]+o[(i+1)%n])%m for i in range(n)})==n
for n in range(4,31,2):
    ms=[m for m in range(n|1, 2*n+2, 2)]
    w=[]
    for i in range(n):
        for j in range(i+1,n):
            o=list(range(i))+list(range(j,i-1,-1))+list(range(j+1,n))
            if all(good(o,m) for m in ms): w.append((i,j))
    print(n, w[:20])
