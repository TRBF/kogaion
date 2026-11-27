from rung import *
import itertools
from collections import defaultdict
PERMS=list(itertools.permutations(W))
def ap(p,s):
    a,A,b,B=s
    return (p[a],frozenset(p[z] for z in A),p[b],frozenset(p[z] for z in B))
def orbit(s): return frozenset(ap(p,s) for p in PERMS)
def compat(s,t): return s[0]==t[0] and s[2]==t[2] and not(s[1]&t[1]) and not(s[3]&t[3])
C=frozenset(closure_type())
orb={}
for s in ALL:
    if s not in orb:
        o=orbit(s)
        for t in o: orb[t]=o
reps=sorted(set(orb.values()),key=len)
def kind(s):
    a,A,b,B=s
    return (a==b, len(A&B), a in B, b in A)
rcache={}
def R(O):
    if O not in rcache: rcache[O]=frozenset(rung(O))
    return rcache[O]
def anycompat(S1,S2):
    idx=defaultdict(list)
    for t in S1: idx[(t[0],t[2])].append(t)
    for r in S2:
        for t in idx[(r[0],r[2])]:
            if not(t[1]&r[1]) and not(t[3]&r[3]): return True
    return False
if __name__=="__main__":
    print("orbits:",len(reps),[(len(o),kind(next(iter(o)))) for o in reps])
    bad=[]
    for o in reps:
        s=next(iter(o))
        O1=o|C
        for s2 in ALL:
            if not compat(s,s2): continue
            O2=orb[s2]|C
            if not anycompat(O1,R(O2)): bad.append((s,s2))
    print("bad:",len(bad))
    from collections import Counter
    print(Counter((kind(a),kind(b)) for a,b in bad))
