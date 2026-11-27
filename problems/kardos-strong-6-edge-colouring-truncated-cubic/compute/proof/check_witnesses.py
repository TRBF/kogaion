"""Independent checker for the hand-checkable witnesses in attempts/01-reduction-and-class1.md.
A local state at a vertex with ports (P0,P1,P2) is given by external colours (c0,c1,c2) and exposed pairs (E0,E1,E2).
Validity: {c0,c1,c2} distinct; I = complement; each Ei = I minus h_i for a bijection h (i.e. Ei subset I, |Ei|=2, the
missing elements I-Ei are pairwise distinct).  Interface across an edge: same colour, disjoint exposed pairs."""
def valid_local(c,E):
    O=set(range(6)); I=O-set(c)
    if len(set(c))!=3: return False
    miss=[]
    for e in E:
        e=set(e)
        if len(e)!=2 or not e<=I: return False
        miss.append((I-e).pop())
    return len(set(miss))==3
def iface(c1,E1,c2,E2): return c1==c2 and not(set(E1)&set(E2))
def is_C(s): a,A,b,B=s; return a==b and not(set(A)&set(B)) and a not in A and b not in B
def rung_ok(left,u,v,right):
    """left = state (a,A,b,B) of the D1 side at (p,q) ; u=(c,E) ports (p,x,v); v=(c,E) ports (q,y,u); right=(c,X,d,Y) at (x,y)"""
    (a,A,b,B)=left; (cu,Eu),(cv,Ev)=u,v; (c,X,d,Y)=right
    return (valid_local(cu,Eu) and valid_local(cv,Ev) and iface(cu[0],Eu[0],a,A) and iface(cv[0],Ev[0],b,B)
            and iface(cu[1],Eu[1],c,X) and iface(cv[1],Ev[1],d,Y) and iface(cu[2],Eu[2],cv[2],Ev[2]))
def chain_ok(start,rungs,end):
    """rungs list of (u,v) with ports (dangling, toD, rung); start = D-state; returns resulting state and validity"""
    s=start
    for (cu,Eu),(cv,Ev) in rungs:
        (c,X,d,Y)=s
        if not(valid_local(cu,Eu) and valid_local(cv,Ev) and iface(cu[1],Eu[1],c,X) and iface(cv[1],Ev[1],d,Y)
               and iface(cu[2],Eu[2],cv[2],Ev[2])): return False
        s=(cu[0],set(Eu[0]),cv[0],set(Ev[0]))
    return s==end
S=lambda *x:set(x)
# k=2 and k=3 witnesses (start in C, end in C)
st=(0,S(1,2),0,S(3,4))
r1=(((1,0,2),[S(4,5),S(3,4),S(3,5)]),((3,0,2),[S(4,5),S(1,5),S(1,4)]))
r2=(((4,1,5),[S(2,3),S(0,2),S(0,3)]),((4,3,5),[S(0,1),S(0,2),S(1,2)]))
print("k=2 witness:",chain_ok(st,[r1,r2],(4,S(2,3),4,S(0,1))), is_C((4,S(2,3),4,S(0,1))))
r2b=(((0,1,4),[S(3,5),S(2,3),S(2,5)]),((5,3,4),[S(0,2),S(1,2),S(0,1)]))
r3b=(((2,0,3),[S(4,5),S(1,4),S(1,5)]),((2,5,3),[S(0,1),S(1,4),S(0,4)]))
print("k=3 witness:",chain_ok(st,[r1,r2b,r3b],(2,S(4,5),2,S(0,1))), is_C((2,S(4,5),2,S(0,1))))
# k=1 witnesses: (type, D1 state, D2 state in C, u, v)
W=[(1,(0,S(1,3),1,S(0,3)),(5,S(0,4),5,S(1,3)),((0,5,3),[S(2,4),S(1,2),S(1,4)]),((1,5,3),[S(2,4),S(0,4),S(0,2)])),
   (4,(2,S(0,1),4,S(0,1)),(1,S(0,3),1,S(2,4)),((2,1,0),[S(3,5),S(4,5),S(3,4)]),((4,1,0),[S(2,3),S(3,5),S(2,5)])),
   (6,(3,S(1,5),5,S(0,2)),(1,S(3,4),1,S(2,5)),((3,1,2),[S(0,4),S(0,5),S(4,5)]),((5,1,2),[S(3,4),S(0,4),S(0,3)])),
   (7,(1,S(2,3),0,S(1,4)),(3,S(1,4),3,S(0,5)),((1,3,4),[S(0,5),S(2,5),S(0,2)]),((0,3,4),[S(2,5),S(1,2),S(1,5)])),
   (8,(2,S(4,5),3,S(2,4)),(5,S(0,4),5,S(1,3)),((2,5,4),[S(0,1),S(1,3),S(0,3)]),((3,5,4),[S(0,1),S(0,2),S(1,2)])),
   (9,(0,S(1,5),5,S(0,2)),(1,S(0,3),1,S(2,4)),((0,1,2),[S(3,4),S(4,5),S(3,5)]),((5,1,2),[S(3,4),S(0,3),S(0,4)])),
   (10,(5,S(0,3),0,S(1,3)),(1,S(3,4),1,S(0,5)),((5,1,3),[S(2,4),S(0,2),S(0,4)]),((0,1,3),[S(4,5),S(2,4),S(2,5)])),
   (11,(3,S(1,5),0,S(4,5)),(1,S(2,3),1,S(0,5)),((3,1,5),[S(2,4),S(0,4),S(0,2)]),((0,1,5),[S(2,3),S(2,4),S(3,4)]))]
for t,left,right,u,v in W:
    print("k=1 witness type",t,":",rung_ok(left,u,v,right),"right in C:",is_C(right))
