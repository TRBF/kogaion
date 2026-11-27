# Independent check: expand Q symbolically (n=4,5,6) and read off coefficients.
import sympy as sp, sys
for n in (4,5,6):
    y=sp.symbols('y2:%d'%(n+1)); x=(0,)+y
    s=[x[i]+x[(i+1)%n] for i in range(n)]
    Q=1
    for i in range(n-1):
        for j in range(i+1,n-1): Q*=y[j]-y[i]
    for i in range(n):
        for j in range(i+1,n):
            if (j-i)%n not in (1,n-1): Q*=s[j]-s[i]
    Pl=sp.Poly(sp.expand(Q),*y)
    print(n,Pl.total_degree(),[Pl.coeff_monomial(sp.Mul(*[y[i]**(n-2-(i==k)) for i in range(n-1)])) for k in range(n-1)])
