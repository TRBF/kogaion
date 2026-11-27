"""(1) w-gadget: which orbit types of a 2-pole D are compatible with a single new vertex w adjacent to both poles
   (w has a dangling third edge) -> 1-pole D+w.
   (2) For each good orbit type t: explicit witness s in orbit(t), c in C, local states at rung u,v with D1-state s at (p,q),
   rung (u,v), D2-state c at (x,y)."""
import itertools
from k1 import orb, reps, kind, compat, ap, PERMS
from rung import ALL, closure_type, byport, W
C=closure_type()
idx={o:i for i,o in enumerate(reps)}
# (1) w-gadget states: ports (to p, to q, dangling); state seen by D at (p,q): (a=c_p, Wp, b=c_q, Wq)
wstates=set()
for perm in itertools.permutations(W):
    c=perm[:3]; h=perm[3:]; I=set(h)
    P=[frozenset(I-{h[i]}) for i in range(3)]
    wstates.add((c[0],P[0],c[1],P[1]))
wc=[any(compat(next(iter(reps[i])) ,ws) for ws in wstates) for i in range(12)]
# need orbit-level: orbit i compatible with some w-state
wc=[any(compat(s,ws) for s in reps[i] for ws in wstates if s[0]==ws[0] and s[2]==ws[2]) for i in range(12)]
for i in range(12): print("orbit",i,kind(next(iter(reps[i]))),"compatible with w-gadget:",wc[i])
# (2) witnesses
def rung_pairs(t,c):
    # D1 state t at (p,q): (a,A,b,B); D2 state c at (x,y): (c1,X,d1,Y). u: ports (p, x, v); v: ports (q, y, u)
    a,A,b,B=t; c1,X,d1,Y=c
    for cu,Pu in byport[c1]:   # byport indexes by colour at port 1 (= toward D2)
        if cu[0]!=a or Pu[1]&X or Pu[0]&A: continue
        for cv,Pv in byport[d1]:
            if cv[0]!=b or Pv[1]&Y or Pv[0]&B or cv[2]!=cu[2] or Pu[2]&Pv[2]: continue
            return (cu,Pu,cv,Pv)
    return None
for i in [1,4,6,7,8,9,10,11]:
    found=None
    for s in reps[i]:
        for c in C:
            w=rung_pairs(s,c)
            if w: found=(s,c,w);break
        if found: break
    s,c,(cu,Pu,cv,Pv)=found
    fs=lambda S:'{'+','.join(map(str,sorted(S)))+'}'
    print(f"type {i} {kind(s)}: D1 state (a,A,b,B)=({s[0]},{fs(s[1])},{s[2]},{fs(s[3])}); D2 state ({c[0]},{fs(c[1])},{c[2]},{fs(c[3])}); "
          f"u: ext(p,x,v)={cu} exposed={[fs(z) for z in Pu]}; v: ext(q,y,u)={cv} exposed={[fs(z) for z in Pv]}")
