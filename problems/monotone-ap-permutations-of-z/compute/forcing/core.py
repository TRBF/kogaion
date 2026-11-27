"""Extract a small UNSAT core (4-AP constraints + lag facts) for the cross-lag window problem,
and re-check UNSAT with independent solvers (Glucose4, Minisat22, Cadical153).
usage: core.py N R K mode"""
import sys, itertools
from fractions import Fraction
from pysat.solvers import Cadical153, Glucose4, Minisat22
N=int(sys.argv[1]); R=Fraction(sys.argv[2]); K=int(sys.argv[3]); mode=sys.argv[4]
W=list(range(-N,N+1)); idx={v:i for i,v in enumerate(W)}; n=len(W)
var={}
def o(x,y):
    i,j=idx[x],idx[y]
    if i<j: return var.setdefault((i,j),len(var)+1)
    return -var.setdefault((j,i),len(var)+1)
for i in range(n):
    for j in range(i+1,n): o(W[i],W[j])
base=[]
for a,b,c in itertools.permutations(W,3):
    if idx[a]<idx[b] and idx[a]<idx[c]:
        base.append([-o(a,b),-o(b,c),o(a,c)]); base.append([o(a,b),o(b,c),-o(a,c)])
sel={}; top=[len(var)]
def newsel(tag):
    top[0]+=1; sel[top[0]]=tag; return top[0]
soft=[]
for a in W:
    for d in range(1,N+1):
        t=[a+k*d for k in range(4)]
        if t[3]>N: break
        s=newsel(('AP',tuple(t)))
        soft.append([-s,-o(t[0],t[1]),-o(t[1],t[2]),-o(t[2],t[3])])
        soft.append([-s,-o(t[3],t[2]),-o(t[2],t[1]),-o(t[1],t[0])])
def sgn(x): return x>=0
for x in W:
    for y in W:
        if x==y: continue
        if mode=='cross' and sgn(x)==sgn(y): continue
        if abs(x)>R*abs(y)+K:
            s=newsel(('LAG',y,x)); soft.append([-s,o(y,x)])
allcl=base+soft
assum=list(sel.keys())
for S in (Cadical153,Glucose4,Minisat22):
    with S(bootstrap_with=allcl) as s:
        print(S.__name__, 'SAT' if s.solve(assumptions=assum) else 'UNSAT')
# iterative core shrinking (deletion-based MUS on selectors)
s=Cadical153(bootstrap_with=allcl)
assert not s.solve(assumptions=assum)
core=list(s.get_core())
for _ in range(3):
    s.solve(assumptions=core); core=list(s.get_core())
print('core after refinement', len(core))
i=0
while i<len(core):
    trial=core[:i]+core[i+1:]
    if not s.solve(assumptions=trial):
        c2=set(s.get_core()); core=[c for c in trial if c in c2]
    else: i+=1
aps=sorted(sel[c][1] for c in core if sel[c][0]=='AP')
lags=sorted((sel[c][1],sel[c][2]) for c in core if sel[c][0]=='LAG')
print('MUS size: %d APs, %d lag facts'%(len(aps),len(lags)))
print('APs:',aps); print('lag facts (y before x):',lags)
