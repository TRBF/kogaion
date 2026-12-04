"""Targeted test of (ND): b with values in {0,1,3} only (d=2), nonzero zero-sum, x in supp b:
exists realization f with comp_x(H_2(f)) containing V \\ supp b.  Includes constant b (all 1 or all 3).
Usage: nd.py file.g6 index nsamples seed maxsupp"""
import sys, random
import networkx as nx
from ekc import setup, realizations
path, gi, ns, seed, maxs = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
lines=[l.strip() for l in open(path,'rb') if l.strip()]
G=nx.convert_node_labels_to_integers(nx.from_graph6_bytes(lines[gi]))
S=setup(G); n,adj,E,eidx=S[0],S[1],S[2],S[3]
def comp(f,x,d):
    s={x}; st=[x]
    while st:
        a=st.pop()
        for u in adj[a]:
            if u not in s and f[eidx[(min(a,u),max(a,u))]]!=d: s.add(u); st.append(u)
    return s
rnd=random.Random(seed); tests=fails=nonadm=inexact=0; cst=0
for _ in range(ns):
    k=2*rnd.randint(1,maxs//2); Sp=rnd.sample(range(n),k)
    while True:
        mode=rnd.random()
        vals=[1]*k if mode<0.25 else [rnd.choice((1,3)) for _ in range(k)]
        if sum(v==3 for v in vals)%2==0: break   # zero-sum: |supp| even and #3's even
    if len(set(vals))==1: cst+=1
    b=[0]*n
    for v,c in zip(Sp,vals): b[v]=c
    R=realizations(S,b,30000)
    if not R: nonadm+=1; print('NONADM',{v:b[v] for v in Sp}); continue
    if len(R)>=30000: inexact+=1
    out=set(v for v in range(n) if b[v]==0)
    for x in Sp:
        tests+=1
        if not any(out<=comp(f,x,2) for f in R):
            fails+=1; print('ND FAIL',{v:b[v] for v in Sp},x,len(R),flush=True)
print('graph',gi,'n',n,'ND tests',tests,'fails',fails,'constant b sampled',cst,'nonadm',nonadm,'inexact',inexact,flush=True)
