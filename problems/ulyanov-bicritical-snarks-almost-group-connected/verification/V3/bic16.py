import itertools, sys
from core import *
for fn in sys.argv[1:]:
    tot=0; c2=0; bics=[]
    for line in open(fn):
        n,E=g6_decode(line); tot+=1
        if colourable(n,E): continue
        c2+=1
        if all(colourable(n,E,p) for p in itertools.combinations(range(n),2)):
            bics.append((line.strip(), girth(n,E), cyc_edge_conn_ge4(n,E)))
    print(fn, tot, 'class2', c2, 'bicritical', bics)
