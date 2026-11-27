# even L in [(m+5)/2, m-1]: search identity-with-one-reversed-block orderings
def ok(order, m):
    n=len(order); s={(order[i]+order[(i+1)%n])%m for i in range(n)}; return len(s)==n
res={}
for m in range(7,60,2):
    for L in range((m+5)//2,m):
        if L%2: continue
        sols=[]
        for i in range(L):
            for j in range(i+2,L+1):
                o=list(range(L)); o[i:j]=o[i:j][::-1]
                if ok(o,m): sols.append((i,j))
        res[(m,L)]=sols
        print(m,L,len(sols),sols[:6])
