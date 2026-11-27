import itertools, sys
from gf import GF
from singer import build, latin_ok, nbad
m=int(sys.argv[1]); F=GF(m); N=F.q; cnt=0; good=[]
for perm in itertools.permutations(range(N)):
    f=list(perm)
    for kappa in range(1,N):
        if latin_ok(F,f,kappa):
            cnt+=1
            if nbad(F,build(F,f,kappa))==0: good.append((f,kappa))
print('latin',cnt,'good',len(good)); print(good[:10])
