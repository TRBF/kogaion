# For each n, choose a few monomials (from cyc0 = "x_1 fixed to 0", then cyc = unfixed reduced P')
# whose integer coefficients have no common odd prime factor.  Output = certificate table.
import json, math, os, sys
from sympy import factorint
def load(mode,n):
    f=f"res_{mode}_{n}.json"
    if not os.path.exists(f): return []
    return [(mode,tuple(t),int(c)) for t,c in json.load(open(f)) if int(c)!=0]
def oddpart(g):
    while g and g%2==0: g//=2
    return g
for n in range(4,int(sys.argv[1])+1):
    cands=load('cyc0',n)+load('cyc',n)
    cands.sort(key=lambda r:(r[0]!='cyc0',abs(r[2])))
    chosen=[cands[0]]; g=oddpart(abs(cands[0][2]))
    while g>1:
        # pick candidate minimizing gcd
        best=min(cands,key=lambda r:(math.gcd(g,r[2]),r[0]!='cyc0',abs(r[2])))
        if math.gcd(g,best[2])==g: break
        chosen.append(best); g=math.gcd(g,oddpart(abs(best[2])))
    print(f"n={n}: odd gcd={g}")
    for mode,t,c in chosen: print(f"   {mode:5s} t={t}  coeff={c} = {dict(factorint(c))}")
