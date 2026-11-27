import sympy as sp
def Q(n):
    y=sp.symbols('y2:%d'%(n+1)); x=[0]+list(y)
    s=[x[i]+x[(i+1)%n] for i in range(n)]
    f=1
    for i in range(1,n):
        for j in range(i+1,n):
            f*= (x[j]-x[i])
    for i in range(n):
        for j in range(i+1,n):
            if (j-i)%n not in (1,n-1): f*=(s[j]-s[i])
    return sp.Poly(sp.expand(f),*y), y
for n in (4,5,6):
    P,y=Q(n); print(n,P.total_degree(),(n-1)*(n-2)-1)
    for k in range(n-2,-1,-1):
        e=[n-2]*(n-1); e[k]-=1
        print('  deficit y%d'%(k+2), e, P.coeff_monomial(tuple(e)))
