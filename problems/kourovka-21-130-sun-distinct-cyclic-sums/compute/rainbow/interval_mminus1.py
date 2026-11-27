# L = m-1: A={0..m-2} in Z_m. Search identity with two block reversals.
def ok(order, m):
    n=len(order); s={(order[i]+order[(i+1)%n])%m for i in range(n)}; return len(s)==n
for m in range(7,40,2):
    L=m-1; sols=[]
    for i in range(L):
        for j in range(i+2,L+1):
            for k in range(j,L):
                for l in range(k+2,L+1):
                    o=list(range(L)); o[i:j]=o[i:j][::-1]; o[k:l]=o[k:l][::-1]
                    if ok(o,m): sols.append((i,j,k,l))
    # look for ones with j-i==2 and l-k==2 (two transpositions)
    tw=[s for s in sols if s[1]-s[0]==2 and s[3]-s[2]==2]
    print(m,len(sols),tw[:8], sols[:5])
