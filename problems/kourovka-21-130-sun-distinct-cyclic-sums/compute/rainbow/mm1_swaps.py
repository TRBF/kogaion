# A={0..m-2} in Z_m, orderings = identity with a set of disjoint adjacent transpositions (positions i<->i+1)
def ok(order, m):
    n=len(order); s={(order[i]+order[(i+1)%n])%m for i in range(n)}; return len(s)==n
def sols(m):
    L=m-1; out=[]
    def rec(i,o,sw):
        if i>=L-1:
            if ok(o,m): out.append(tuple(sw))
            return
        rec(i+1,o,sw)
        o2=o[:]; o2[i],o2[i+1]=o2[i+1],o2[i]; rec(i+2,o2,sw+[i])
    rec(0,list(range(L)),[])
    return out
for m in [11,15,19,23]:
    S=sols(m); print(m,len(S)); 
    for s in S[:12]: print("   ",s)
