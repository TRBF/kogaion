from k1 import *
from polestates import states, diamond, add_rung
import itertools
sets=list(reps)
idx={o:i for i,o in enumerate(sets)}
CI=idx[C]
print("C index",CI)
def orbits_of(S): return sorted(set(idx[orb[s]] for s in S))
D,u,v=diamond(); Sd=states(D,u,v); Sd1=rung(Sd)
print("diamond orbits",orbits_of(Sd)); print("rung+diamond orbits",orbits_of(Sd1))
for i,o in enumerate(sets): print(i,len(o),kind(next(iter(o))))
# good[i][j]: orbit i compat rung(orbit j)
good=[[anycompat(sets[i],R(sets[j])) for j in range(12)] for i in range(12)]
compatO=[[anycompat(sets[i],sets[j]) for j in range(12)] for i in range(12)]
# case |D2|=4: D2 = diamond exactly
print("D2=diamond: C compat rung(diamond):",anycompat(C,Sd1))
# general: S,T unions of orbits containing C. constraints:
# (Z) S compat rung(diamond) nonempty  [valid if |D2|>4]; T likewise [if |D1|>4]
zS=[anycompat(sets[i],Sd1) for i in range(12)]
print("orbits compatible with rung+diamond:",[i for i in range(12) if zS[i]])
bad=[]
for mask in range(1<<12):
    if not mask>>CI&1: continue
    S=[i for i in range(12) if mask>>i&1]
    if not any(zS[i] for i in S): continue
    for mask2 in range(1<<12):
        if not mask2>>CI&1: continue
        T=[i for i in range(12) if mask2>>i&1]
        if not any(zS[i] for i in T): continue
        if not any(good[i][j] for i in S for j in T): bad.append((S,T))
print("unresolved (S,T) with both diamond constraints:",len(bad)); print(bad[:10])
