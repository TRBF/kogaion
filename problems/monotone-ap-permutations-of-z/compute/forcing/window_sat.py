"""SAT test: is there a linear order on W=[-N,N] with no monotone 4-AP and with
   lag constraints  y before x  whenever |x| > R*|y| + K  and
   (mode 'cross') x,y have opposite signs (x>=0 vs x<0), or (mode 'half') x>=0>y, or (mode 'all') any signs,
   or (mode 'none') no lag constraint (pure window question).
Any list of Z satisfying the constraints restricts to such an order on W, so UNSAT => no list.
usage: window_sat.py N R K mode"""
import sys, itertools
from fractions import Fraction
from pysat.solvers import Cadical153
N=int(sys.argv[1]); R=Fraction(sys.argv[2]); K=int(sys.argv[3]); mode=sys.argv[4]
W=list(range(-N,N+1)); idx={v:i for i,v in enumerate(W)}; n=len(W)
var={}
def o(x,y):  # literal for "x before y"
    i,j=idx[x],idx[y]
    if i<j: return var.setdefault((i,j),len(var)+1)
    return -var.setdefault((j,i),len(var)+1)
for i in range(n):
    for j in range(i+1,n): o(W[i],W[j])
cl=[]
for a,b,c in itertools.permutations(W,3):
    if idx[a]<idx[b] and idx[a]<idx[c]:
        cl.append([-o(a,b),-o(b,c),o(a,c)])
        cl.append([o(a,b),o(b,c),-o(a,c)])
napp=0
for a in W:
    for d in range(1,N+1):
        t=[a+k*d for k in range(4)]
        if t[3]>N: break
        napp+=1
        cl.append([-o(t[0],t[1]),-o(t[1],t[2]),-o(t[2],t[3])])
        cl.append([-o(t[3],t[2]),-o(t[2],t[1]),-o(t[1],t[0])])
nl=0
def sgn(x): return x>=0
if mode!='none':
    for x in W:
        for y in W:
            if x==y: continue
            if mode=='cross' and sgn(x)==sgn(y): continue
            if mode=='half' and not (x>=0 and y<0): continue  # only: nonneg x listed before neg y needs x <= R|y|+K
            if abs(x)>R*abs(y)+K: cl.append([o(y,x)]); nl+=1
s=Cadical153(bootstrap_with=cl)
r=s.solve()
print(f"N={N} R={R} K={K} mode={mode} vars={len(var)} clauses={len(cl)} 4APs={napp} lagunits={nl} -> {'SAT' if r else 'UNSAT'}")
if r:
    m=set(l for l in s.get_model() if l>0)
    import functools
    def cmp(x,y):
        if x==y: return 0
        l=o(x,y); return -1 if ((l>0 and l in m) or (l<0 and -l not in m)) else 1
    print(sorted(W,key=functools.cmp_to_key(cmp)))
