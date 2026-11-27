from rung import *
from ladder_facts import rung_witness
C=closure_type()
s0=(0,frozenset({1,2}),0,frozenset({3,4}))
fs=lambda S:'{'+','.join(map(str,sorted(S)))+'}'
def show(w): cu,Pu,cv,Pv=w; return f"u ext(dangling,toD,rung)={cu} exposed={[fs(z) for z in Pu]} | v ext={cv} exposed={[fs(z) for z in Pv]}"
W1=rung_witness(s0)
for t1,w1 in W1.items():
    for t2,w2 in rung_witness(t1).items():
        for t3,w3 in rung_witness(t2).items():
            if t3 in C:
                print("start",s0); print("rung1",show(w1),"->",t1); print("rung2",show(w2),"->",t2); print("rung3",show(w3),"->",t3); raise SystemExit
