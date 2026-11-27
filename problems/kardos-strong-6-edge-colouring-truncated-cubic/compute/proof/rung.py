# States of a 2-pole: (a, A, b, B): a,b in range(6), A,B frozensets of size 2, a notin A, b notin B.
# Rung operation: D = D' + u,v with edges u-x, v-y, u-v; dangling at u and v.
import itertools
from functools import lru_cache
W=range(6)
def all_states():
    S=[]
    for a in W:
        for A in itertools.combinations([z for z in W if z!=a],2):
            for b in W:
                for B in itertools.combinations([z for z in W if z!=b],2):
                    S.append((a,frozenset(A),b,frozenset(B)))
    return S
ALL=all_states()
def local_states():
    # ports (0: dangling, 1: to D', 2: rung); returns list of (c0,c1,c2,P0,P1,P2)
    L=[]
    for perm in itertools.permutations(W):
        c=perm[:3]; h=perm[3:]
        I=set(h)
        P=[frozenset(I-{h[i]}) for i in range(3)]
        L.append((c,P))
    return L
LOC=local_states()
# index by (c1, P1) for port to D'
from collections import defaultdict
byport=defaultdict(list)
for c,P in LOC:
    byport[c[1]].append((c,P))
def rung(S):
    out=set()
    for (c,X,d,Y) in S:
        for cu,Pu in byport[c]:
            if Pu[1]&X: continue
            e=cu[2]
            for cv,Pv in byport[d]:
                if cv[2]!=e: continue
                if Pv[1]&Y: continue
                if Pu[2]&Pv[2]: continue
                out.add((cu[0],Pu[0],cv[0],Pv[0]))
    return out
def closure_type():
    return set(s for s in ALL if s[0]==s[2] and not (s[1]&s[3]))
def kind(s):
    a,A,b,B=s
    return (a==b, len(A&B), a in B, b in A)
if __name__=="__main__":
    C=closure_type(); print("closure-type",len(C))
    S=C
    for k in range(1,6):
        S2=rung(S)
        print(k,len(S2), "contains C:",C<=S2, "has a=b,A!=B:",any(s[0]==s[2] and s[1]!=s[3] for s in S2))
        S=S2
    # what's missing from rung(C)
    R=rung(C)
    from collections import Counter
    print(Counter(kind(s) for s in ALL if s not in R))
    print(Counter(kind(s) for s in R))
