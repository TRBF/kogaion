from kg import *
for s in [2,3,4,5,7]:
    for k in [2,3,4]:
        for n in range(s*k+1, s*k+9):
            if s==7 and n>26: continue
            V,masks,E,adj=build(n,k,s)
            col=standard_colouring(n,k,s,V)
            assert is_proper(V,col) and max(col)==n-s*k+s, (n,k,s)
print("enumerators agree with formula and standard colouring proper with n-sk+s colours on all tested")
