import sys, numpy as np, json, cmath, math
from cegar import run
# triangle given by sides (1, a, b) as z with |z| = b, |1-z| = a  (any order)
a=float(sys.argv[1]); b=float(sys.argv[2]); k=int(sys.argv[3])
x=(1+b*b-a*a)/2; z=complex(x, math.sqrt(b*b-x*x))
print('sides 1',a,b,'z',z,'k',k,flush=True)
pts,E,st,hist=run(z,k=k,rounds=int(sys.argv[4]),batch=int(sys.argv[5]),maxpts=int(sys.argv[6]))
print('final',st,len(pts),len(E))
