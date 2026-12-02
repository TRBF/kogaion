import itertools, sys
from core import *
from realize import realizations, comp_x
for fn in sys.argv[1:]:
    fails=0; graphs=0; pairs=0
    for line in open(fn):
        n,E=g6_decode(line)
        if colourable(n,E): continue
        graphs+=1
        for x,y in itertools.combinations(range(n),2):
            if not colourable(n,E,(x,y)): continue
            pairs+=1
            U=set()
            for c in (1,2,3):
                b=[0]*n; b[x]=c; b[y]=c
                for f in realizations(n,E,b,'Z22'):
                    for d in (1,2,3):
                        if d!=c: U|=comp_x(n,E,f,d,x)
                if len(U)==n: break
            if len(U)<n: fails+=1; print('FAIL',line.strip(),x,y,sorted(set(range(n))-U))
    print(fn,'class2 graphs',graphs,'colourable pairs',pairs,'KC failing pairs',fails,flush=True)
