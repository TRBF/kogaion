"""Exact finite facts used in the 2-edge-cut (ladder) lemma.
C = closure-type states (a,A,a,B), A cap B empty.  Phi = rung operator (rung.py), validated against brute force."""
from rung import *
import itertools
C=closure_type()
P1=rung(C); P2=rung(P1); P3=rung(P2)
print("|C|",len(C),"|Phi C|",len(P1),"|Phi^2 C|",len(P2),"|Phi^3 C|",len(P3))
print("Phi^2 C contains C:",C<=P2,"  Phi(Phi^2 C)==Phi^2 C:",P3==P2)
print("Phi C contains a state with a==b:",any(s[0]==s[2] for s in P1))
part=set(s for s in ALL if s[0]!=s[2] and not(s[1]&s[3]) and s[0] not in s[3] and s[2] not in s[1])
print("|partition states|",len(part),"Phi^2 C == ALL minus partition:",P2==set(ALL)-part)
# explicit witness: c0 in C, two rungs, end state in C
byport_list=byport
def rung_witness(s):
    (c,X,d,Y)=s; out={}
    for cu,Pu in byport[c]:
        if Pu[1]&X: continue
        e=cu[2]
        for cv,Pv in byport[d]:
            if cv[2]!=e or Pv[1]&Y or Pu[2]&Pv[2]: continue
            t=(cu[0],Pu[0],cv[0],Pv[0])
            out.setdefault(t,(cu,Pu,cv,Pv))
    return out
s0=(0,frozenset({1,2}),0,frozenset({3,4}))
W1=rung_witness(s0)
done=False
for t1,w1 in W1.items():
    W2=rung_witness(t1)
    for t2,w2 in W2.items():
        if t2 in C:
            print("witness: D-state",s0,"\n rung1 (u: ext colours (dangling,toD,rung), exposed pairs) ",w1,"\n -> state",t1,"\n rung2",w2,"\n -> state",t2)
            done=True;break
    if done: break
