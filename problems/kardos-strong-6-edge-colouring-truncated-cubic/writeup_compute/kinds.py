# fourth-reader check: 12 kinds = S6 orbits; F2 witness left states cover Gw + equal kind
from itertools import combinations, permutations
O=range(6)
def kind(a,A,b,B): return (a==b, len(A&B), a in B, b in A)
states=[(a,frozenset(A),b,frozenset(B)) for a in O for A in combinations([x for x in O if x!=a],2) for b in O for B in combinations([x for x in O if x!=b],2)]
states=[(a,frozenset(A),b,frozenset(B)) for a,A,b,B in states]
print(len(states))
# orbits
seen=set(); orbits=[]
for s in states:
    if s in seen: continue
    orb=set()
    for p in permutations(O):
        a,A,b,B=s; orb.add((p[a],frozenset(p[x] for x in A),p[b],frozenset(p[x] for x in B)))
    seen|=orb; orbits.append(orb)
print("orbits",len(orbits))
print("each orbit one kind:",all(len({kind(*t) for t in o})==1 for o in orbits), "distinct kinds:",len({kind(*next(iter(o))) for o in orbits}))
for o in orbits:
    print(kind(*next(iter(o))), len(o))
S=lambda *x:frozenset(x)
W=[(0,S(1,3),1,S(0,3)),(2,S(0,1),4,S(0,1)),(3,S(1,5),5,S(0,2)),(1,S(2,3),0,S(1,4)),(2,S(4,5),3,S(2,4)),(0,S(1,5),5,S(0,2)),(5,S(0,3),0,S(1,3)),(3,S(1,5),0,S(4,5))]
def name(k):
    eq,i,aB,bA=k
    if eq: return "a=b"
    if i==2: return "equal"
    if i==0 and not aB and not bA: return "partition"
    return "Gw"
ks=[kind(*w) for w in W]; print([ (k,name(k)) for k in ks]); print("distinct",len(set(ks)))
