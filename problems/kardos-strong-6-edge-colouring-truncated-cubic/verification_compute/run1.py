from states import *
import time
# orbits = kinds
seen=set(); orbits=[]
for s in ALL:
    if s in seen: continue
    o=orbit_closure([s]); seen|=o; orbits.append(o)
print("number of S6 orbits:",len(orbits))
print("kinds per orbit unique:", all(len({kind(x) for x in o})==1 for o in orbits), "distinct kinds:",len({kind(next(iter(o))) for o in orbits}))
Cset={s for s in ALL if s[0]==s[2] and not (s[1]&s[3])}
print("|C|=",len(Cset))
partition=lambda s: s[0]!=s[2] and not(s[1]&s[3]) and s[0] not in s[3] and s[2] not in s[1]
equal=lambda s: s[0]!=s[2] and s[1]==s[3]
Gw=lambda s: s[0]!=s[2] and not partition(s) and not equal(s)
print("Gw kinds:", sorted({kind(s) for s in ALL if Gw(s)}))
t=time.time()
P1=Phi(Cset); print("|Phi(C)|",len(P1),"a=b states:",sum(1 for s in P1 if s[0]==s[2]), time.time()-t)
P2=Phi(P1); print("|Phi^2(C)|",len(P2),"C subset:",Cset<=P2, "missing kinds", sorted({kind(s) for s in ALL if s not in P2}))
P3=Phi(P2); print("|Phi^3(C)|",len(P3),"C subset:",Cset<=P3)
P4=Phi(P3); print("|Phi^4(C)|",len(P4),"C subset:",Cset<=P4)
# F2: kinds of s compatible with some state of Phi(C)
def compat(s,t): return s[0]==t[0] and s[2]==t[2] and not(s[1]&t[1]) and not(s[3]&t[3])
idx={}
for t_ in P1: idx.setdefault((t_[0],t_[2]),[]).append(t_)
F2={kind(s) for s in ALL if any(compat(s,t_) for t_ in idx.get((s[0],s[2]),[]))}
print("kinds of D1 states completable via single rung against C:", sorted(F2))
print("equals Gw+equal:", F2=={kind(s) for s in ALL if Gw(s) or equal(s)})
# w-gadget: states of D compatible with a vertex w whose ports 0,1 face p,q (port 2 dangling)
W=set()
for (c,P) in LOCAL:
    for s in ALL:
        if s[0]==c[0] and s[2]==c[1] and not(s[1]&P[0]) and not(s[3]&P[1]): W.add(kind(s))
print("w-gadget compatible kinds:",sorted(W)," == Gw:", W=={kind(s) for s in ALL if Gw(s)})
pickle.dump((Cset,P1,P2),open('phi.pkl','wb'))
